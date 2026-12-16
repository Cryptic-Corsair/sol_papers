/*
 * Optional on-device assistant runtime.
 *
 * The model runs locally in the browser through WebLLM/WebGPU. Only the
 * library and model files are fetched; chat prompts are passed to the local
 * engine and are not sent to a hosted model provider.
 *
 * GPU resources are released when the assistant closes or the reader changes paper.
 * The browser's WebLLM cache is deliberately left intact, so later loads can
 * reuse downloaded model assets without keeping the model resident in memory.
 */
import { CreateMLCEngine } from "https://esm.run/@mlc-ai/web-llm@0.2.89";

const MODEL_ID = "Qwen3-0.6B-q4f16_1-MLC";

let engine = null;
let enginePromise = null;
let generationPromise = null;
let unloadPromise = null;
let lifecycle = 0;

async function initialize(onProgress) {
  const requestedLifecycle = lifecycle;

  if (!("gpu" in navigator)) {
    throw new Error("This browser does not expose WebGPU. Use a recent browser on a supported device.");
  }

  for (;;) {
    if (requestedLifecycle !== lifecycle) {
      throw new Error("Model loading was cancelled because the assistant was closed or the paper changed.");
    }

    if (unloadPromise) await unloadPromise;

    if (requestedLifecycle !== lifecycle) {
      throw new Error("Model loading was cancelled because the assistant was closed or the paper changed.");
    }

    if (engine) return;

    if (!enginePromise) {
      const pending = CreateMLCEngine(MODEL_ID, {
        initProgressCallback(report) {
          if (typeof onProgress === "function") {
            const message = typeof report?.text === "string"
              ? report.text
              : "Preparing the on-device model…";
            onProgress(message);
          }
        }
      });

      enginePromise = pending;
      pending.then(
        (loaded) => {
          if (enginePromise === pending) engine = loaded;
        },
        () => {
          if (enginePromise === pending) enginePromise = null;
        }
      );
    }

    const pending = enginePromise;
    const loaded = await pending;

    if (requestedLifecycle !== lifecycle) {
      throw new Error("Model loading was cancelled because the assistant was closed or the paper changed.");
    }

    if (unloadPromise) continue;
    if (!engine) engine = loaded;
    return;
  }
}

async function generate(messages) {
  if (unloadPromise) {
    throw new Error("The on-device model is being unloaded. Reopen the assistant and try again.");
  }
  if (generationPromise) {
    throw new Error("The on-device model is already generating an answer.");
  }

  const activeEngine = engine;
  if (!activeEngine) throw new Error("The on-device model has not been loaded yet.");

  const pending = (async () => {
    const result = await activeEngine.chat.completions.create({
      messages,
      temperature: 0.25,
      max_tokens: 512,
      stream: false
    });

    const content = result?.choices?.[0]?.message?.content;
    if (typeof content === "string" && content.trim()) return content;
    throw new Error("The on-device model returned an empty answer. Try asking a shorter question.");
  })();

  generationPromise = pending;
  try {
    return await pending;
  } finally {
    if (generationPromise === pending) generationPromise = null;
  }
}

async function unload() {
  if (unloadPromise) return unloadPromise;

  // Invalidate any in-flight initialize() call before starting cleanup.
  lifecycle += 1;

  const pendingLoad = enginePromise;
  const pendingGeneration = generationPromise;
  const currentEngine = engine;

  const task = (async () => {
    let activeEngine = currentEngine;

    // A model load cannot be aborted through CreateMLCEngine. If the pane is
    // closed during the first download, wait for it to finish and unload it
    // immediately rather than leaving it resident.
    if (!activeEngine && pendingLoad) {
      try {
        activeEngine = await pendingLoad;
      } catch {
        // A failed load has no GPU model to unload.
      }
    }

    if (activeEngine) {
      try {
        await activeEngine.interruptGenerate();
      } catch {
        // Generation may already have completed.
      }

      if (pendingGeneration) {
        try {
          await pendingGeneration;
        } catch {
          // A cancelled generation is expected during teardown.
        }
      }

      let unloadError = null;
      try {
        await activeEngine.unload();
      } catch (error) {
        unloadError = error;
      } finally {
        if (engine === activeEngine) engine = null;
        if (enginePromise === pendingLoad) enginePromise = null;
      }

      if (unloadError) {
        throw new Error("The on-device model could not fully release its GPU resources.");
      }
    } else if (enginePromise === pendingLoad) {
      enginePromise = null;
    }
  })();

  unloadPromise = task;
  try {
    await task;
  } finally {
    if (unloadPromise === task) unloadPromise = null;
  }
}

window.__onDeviceRuntime = { initialize, generate, unload };
