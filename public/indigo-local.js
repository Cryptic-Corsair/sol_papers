/*
 * Optional on-device Indigo runtime.
 *
 * The model runs locally in the browser through WebLLM/WebGPU. Only the
 * library and model files are fetched; chat prompts are passed to the local
 * engine and are not sent to a hosted model provider.
 */
import { CreateMLCEngine } from "https://esm.run/@mlc-ai/web-llm@0.2.89";

const MODEL_ID = "Qwen3-0.6B-q4f16_1-MLC";
let enginePromise = null;

async function initialize(onProgress) {
  if (!("gpu" in navigator)) {
    throw new Error("This browser does not expose WebGPU. Use a recent Chrome or Edge browser on a supported device.")
  }
  if (!enginePromise) {
    enginePromise = CreateMLCEngine(MODEL_ID, {
      initProgressCallback(report) {
        if (typeof onProgress === "function") {
          const text = typeof report?.text === "string" ? report.text : "Preparing the on-device model…";
          onProgress(text);
        }
      }
    });
  }
  try {
    await enginePromise;
  } catch (error) {
    enginePromise = null;
    throw error;
  }
}

async function generate(messages) {
  if (!enginePromise) throw new Error("The on-device model has not been loaded yet.");
  const engine = await enginePromise;
  const result = await engine.chat.completions.create({
    messages,
    temperature: 0.25,
    max_tokens: 512,
    stream: false
  });
  const content = result?.choices?.[0]?.message?.content;
  if (typeof content === "string" && content.trim()) return content;
  throw new Error("The on-device model returned an empty answer. Try asking a shorter question.");
}

window.__indigoLocalRuntime = { initialize, generate };
