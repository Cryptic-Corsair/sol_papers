// Generates the WPH11 solved-papers audit report (2022 + 2021) as a docx.
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, PageNumber, NumberFormat, AlignmentType, HeadingLevel,
  WidthType, BorderStyle, ShadingType, SectionType, TableOfContents,
  PageBreak, TableLayoutType,
} = require("docx");
const fs = require("fs");
const C = require("./report_content.js");

// ---------------- palette ----------------
const PAL = {
  primary: "1C2A4A", body: "000000", secondary: "5A6A85",
  accent: "8B7E5A", surface: "F5F7FA",
  coverBg: "101C36", coverTitle: "FFFFFF", coverSubtitle: "C7D2E8",
  coverMeta: "AAB8D4", coverAccent: "D9B45C", coverFooter: "8FA0BF",
};

const allNoBorders = {
  top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE },
  left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE },
  insideHorizontal: { style: BorderStyle.NONE }, insideVertical: { style: BorderStyle.NONE },
};
const noBorders = {
  top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE },
  left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE },
};

// ---------------- cover helpers (design-system.md) ----------------
function splitTitleLines(title, charsPerLine) {
  if (title.length <= charsPerLine) return [title];
  const breakAfter = new Set([..."\uff0c\u3002\u3001\uff1b\uff1a\uff01\uff1f", ..."\u7684\u4e0e\u548c\u53ca\u4e4b\u5728\u4e8e\u4e3a", ..."-_\u2014\u2013\u00b7/", ..." \t"]);
  const lines = [];
  let remaining = title;
  while (remaining.length > charsPerLine) {
    let breakAt = -1;
    for (let i = charsPerLine; i >= Math.floor(charsPerLine * 0.6); i--) {
      if (i < remaining.length && breakAfter.has(remaining[i - 1])) { breakAt = i; break; }
    }
    if (breakAt === -1) {
      const limit = Math.min(remaining.length, Math.ceil(charsPerLine * 1.3));
      for (let i = charsPerLine + 1; i < limit; i++) {
        if (breakAfter.has(remaining[i - 1])) { breakAt = i; break; }
      }
    }
    if (breakAt === -1) breakAt = charsPerLine;
    lines.push(remaining.slice(0, breakAt).trim());
    remaining = remaining.slice(breakAt).trim();
  }
  if (remaining) lines.push(remaining);
  if (lines.length > 1 && lines[lines.length - 1].length <= 2) {
    const last = lines.pop();
    lines[lines.length - 1] += last;
  }
  return lines;
}

function calcTitleLayout(title, maxWidthTwips, preferredPt = 40, minPt = 24) {
  // Latin glyph width ~= pt*10 twips, CJK ~= pt*20
  const latin = !/[\u4e00-\u9fff]/.test(title);
  const charWidth = (pt) => pt * (latin ? 10 : 20);
  const charsPerLine = (pt) => Math.floor(maxWidthTwips / charWidth(pt));
  let titlePt = preferredPt, lines;
  while (titlePt >= minPt) {
    const cpl = charsPerLine(titlePt);
    if (cpl < 2) { titlePt -= 2; continue; }
    lines = splitTitleLines(title, cpl);
    if (lines.length <= 3) break;
    titlePt -= 2;
  }
  if (!lines || lines.length > 3) {
    lines = splitTitleLines(title, charsPerLine(minPt));
    titlePt = minPt;
  }
  return { titlePt, titleLines: lines };
}

function calcCoverSpacing(params) {
  const { titleLineCount = 1, titlePt = 36, hasSubtitle = false, hasEnglishLabel = false,
    metaLineCount = 0, fixedHeight = 800, pageHeight = 16838, marginTop = 0, marginBottom = 0 } = params;
  const SAFETY = 1200;
  const usableHeight = pageHeight - marginTop - marginBottom - SAFETY;
  const titleHeight = titleLineCount * (titlePt * 23 + 200);
  const subtitleHeight = hasSubtitle ? (12 * 23 + 600) : 0;
  const englishLabelHeight = hasEnglishLabel ? (9 * 23 + 600) : 0;
  const metaHeight = metaLineCount * (10 * 23 + 100);
  const implicitParaHeight = 3 * 300;
  const contentHeight = titleHeight + subtitleHeight + englishLabelHeight + metaHeight + fixedHeight + implicitParaHeight;
  const remainingSpace = usableHeight - contentHeight;
  const safeRemaining = Math.max(remainingSpace, 400);
  const FOOTER_MIN = 800;
  const rawTop = Math.floor(safeRemaining * 0.45);
  const rawBottom = Math.floor(safeRemaining * 0.45);
  const bottomSpacing = Math.max(rawBottom, FOOTER_MIN);
  const topSpacing = Math.max(rawTop - Math.max(0, FOOTER_MIN - rawBottom), 400);
  const midSpacing = Math.max(safeRemaining - topSpacing - bottomSpacing, 0);
  return { topSpacing, midSpacing, bottomSpacing };
}

function buildCoverR1(config) {
  const P = config.palette;
  const padL = 1200, padR = 800;
  const availableWidth = 11906 - padL - padR - 300;
  const { titlePt, titleLines } = calcTitleLayout(config.title, availableWidth, 40, 24);
  const titleSize = titlePt * 2;
  const spacing = calcCoverSpacing({
    titleLineCount: titleLines.length, titlePt,
    hasSubtitle: !!config.subtitle, hasEnglishLabel: !!config.englishLabel,
    metaLineCount: (config.metaLines || []).length, fixedHeight: 400,
  });
  const accentLeft = { style: BorderStyle.SINGLE, size: 8, color: P.accent, space: 12 };
  const children = [];
  children.push(new Paragraph({ spacing: { before: spacing.topSpacing } }));
  if (config.englishLabel) {
    children.push(new Paragraph({
      indent: { left: padL, right: padR }, spacing: { after: 500 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: P.accent, space: 8 } },
      children: [new TextRun({ text: config.englishLabel.split("").join("  "), size: 18, color: P.accent, font: { ascii: "Calibri", eastAsia: "SimHei" }, characterSpacing: 40 })],
    }));
  }
  for (let i = 0; i < titleLines.length; i++) {
    children.push(new Paragraph({
      indent: { left: padL },
      spacing: { after: i < titleLines.length - 1 ? 100 : 300, line: Math.ceil(titlePt * 23), lineRule: "atLeast" },
      children: [new TextRun({ text: titleLines[i], size: titleSize, bold: true, color: P.titleColor, font: { eastAsia: "SimHei", ascii: "Arial" } })],
    }));
  }
  if (config.subtitle) {
    children.push(new Paragraph({
      indent: { left: padL }, spacing: { after: 800 },
      children: [new TextRun({ text: config.subtitle, size: 24, color: P.subtitleColor, font: { eastAsia: "Microsoft YaHei", ascii: "Arial" } })],
    }));
  }
  for (const line of (config.metaLines || [])) {
    children.push(new Paragraph({
      indent: { left: padL + 200 }, spacing: { after: 80 },
      border: { left: accentLeft },
      children: [new TextRun({ text: line, size: 24, color: P.metaColor, font: { eastAsia: "Microsoft YaHei", ascii: "Arial" } })],
    }));
  }
  children.push(new Paragraph({ spacing: { before: spacing.bottomSpacing } }));
  children.push(new Paragraph({
    indent: { left: padL, right: padR },
    border: { top: { style: BorderStyle.SINGLE, size: 2, color: P.accent, space: 8 } },
    spacing: { before: 200 },
    children: [
      new TextRun({ text: config.footerLeft || "", size: 16, color: P.footerColor, font: { ascii: "Arial" } }),
      new TextRun({ text: "                                        " }),
      new TextRun({ text: config.footerRight || "", size: 16, color: P.footerColor, font: { ascii: "Arial" } }),
    ],
  }));
  return [new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    layout: TableLayoutType.FIXED,
    borders: allNoBorders,
    rows: [new TableRow({
      height: { value: 16838, rule: "exact" },
      children: [new TableCell({
        shading: { type: ShadingType.CLEAR, fill: P.bg }, borders: noBorders,
        children,
      })],
    })],
  })];
}

// ---------------- text helpers ----------------
const BODY_FONT = { ascii: "Times New Roman", eastAsia: "SimSun" };

function runs(text, props) {
  const out = [];
  const re = /\{\^([^}]+)\}/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(new TextRun(Object.assign({ text: text.slice(last, m.index) }, props)));
    out.push(new TextRun(Object.assign({ text: m[1], superScript: true }, props)));
    last = m.index + m[0].length;
  }
  if (last < text.length) out.push(new TextRun(Object.assign({ text: text.slice(last) }, props)));
  return out;
}

function body(text) {
  return new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 312, after: 120 },
    children: runs(text, { size: 24, color: PAL.body, font: BODY_FONT }),
  });
}

function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 360, after: 160, line: 312 },
    children: [new TextRun({ text, bold: true, color: PAL.primary, font: { ascii: "Times New Roman", eastAsia: "SimHei" } })],
  });
}

function caption(text) {
  return new Paragraph({
    keepNext: true,
    spacing: { before: 240, after: 80, line: 312 },
    children: runs(text, { bold: true, size: 21, color: PAL.primary, font: BODY_FONT }),
  });
}

function makeTable(header, rowsData, widths, opts) {
  const o = Object.assign({ boldLastRow: false, cellSize: 20 }, opts || {});
  const thin = { style: BorderStyle.SINGLE, size: 1, color: "C9D2DE" };
  const headerRow = new TableRow({
    tableHeader: true, cantSplit: true,
    children: header.map((text, i) => new TableCell({
      shading: { type: ShadingType.CLEAR, fill: "EEF2F8" },
      margins: { top: 60, bottom: 60, left: 100, right: 100 },
      width: { size: widths[i], type: WidthType.PERCENTAGE },
      children: [new Paragraph({
        spacing: { line: 276 },
        children: [new TextRun({ text, bold: true, size: o.cellSize, color: PAL.primary, font: BODY_FONT })],
      })],
    })),
  });
  const dataRows = rowsData.map((row, ri) => new TableRow({
    cantSplit: true,
    children: row.map((text, i) => new TableCell({
      margins: { top: 50, bottom: 50, left: 100, right: 100 },
      width: { size: widths[i], type: WidthType.PERCENTAGE },
      children: [new Paragraph({
        spacing: { line: 276 },
        children: runs(String(text), {
          size: o.cellSize, color: PAL.body, font: BODY_FONT,
          bold: o.boldLastRow && ri === rowsData.length - 1,
        }),
      })],
    })),
  }));
  return new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    borders: {
      top: { style: BorderStyle.SINGLE, size: 4, color: PAL.accent },
      bottom: { style: BorderStyle.SINGLE, size: 4, color: PAL.accent },
      left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE },
      insideHorizontal: thin, insideVertical: thin,
    },
    rows: [headerRow, ...dataRows],
  });
}

// ---------------- footers / headers ----------------
function pageFooter() {
  return new Footer({
    children: [new Paragraph({
      alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: "808080", font: BODY_FONT })],
    })],
  });
}
function docHeader() {
  return new Header({
    children: [new Paragraph({
      alignment: AlignmentType.CENTER,
      border: { bottom: { style: BorderStyle.SINGLE, size: 2, color: "C9D2DE", space: 4 } },
      children: [new TextRun({ text: "WPH11 solved papers audit, 2022 and 2021 sessions", size: 18, color: "808080", font: BODY_FONT })],
    })],
  });
}

// ---------------- assemble body ----------------
const bodyChildren = [];

bodyChildren.push(h1("1. Executive Summary"));
C.execSummary.forEach(p => bodyChildren.push(body(p)));

bodyChildren.push(h1("2. Scope, Sources and Method"));
C.method.forEach(p => bodyChildren.push(body(p)));

bodyChildren.push(h1("3. Results Overview"));
bodyChildren.push(body(C.overview.intro));
bodyChildren.push(caption(C.overview.table1Caption));
bodyChildren.push(makeTable(C.overview.table1Header, C.overview.table1Rows,
  [17, 8, 10, 9, 15, 11, 15, 15], { boldLastRow: true, cellSize: 20 }));
bodyChildren.push(caption(C.overview.table2Caption));
bodyChildren.push(makeTable(C.overview.table2Header, C.overview.table2Rows,
  [16, 34, 22, 14, 14], { boldLastRow: true, cellSize: 20 }));
C.overview.commentary.forEach(p => bodyChildren.push(body(p)));

C.papers.forEach(paper => {
  bodyChildren.push(h1(paper.heading));
  bodyChildren.push(body(paper.intro));
  bodyChildren.push(caption(paper.caption));
  bodyChildren.push(makeTable(paper.header, paper.rows, [13, 10, 18, 59], { cellSize: 20 }));
});

bodyChildren.push(h1("9. Consolidated Fix List and Recommended Order"));
bodyChildren.push(body(C.fixes.intro));
bodyChildren.push(caption(C.fixes.caption));
bodyChildren.push(makeTable(C.fixes.header, C.fixes.rows, [10, 15, 26, 49], { cellSize: 20 }));

bodyChildren.push(h1("10. Appendix, Verdict Categories and Limitations"));
bodyChildren.push(body(C.appendix.intro));
bodyChildren.push(caption(C.appendix.caption));
bodyChildren.push(makeTable(C.appendix.header, C.appendix.rows, [22, 78], { cellSize: 20 }));
bodyChildren.push(body(C.appendix.closing));

// ---------------- document ----------------
const pgSize = { width: 11906, height: 16838 };
const pgMargin = { top: 1440, bottom: 1440, left: 1701, right: 1417 };

const doc = new Document({
  styles: {
    default: {
      document: {
        run: { font: BODY_FONT, size: 24, color: PAL.body },
        paragraph: { spacing: { line: 312 } },
      },
      heading1: {
        run: { font: { ascii: "Times New Roman", eastAsia: "SimHei" }, size: 32, bold: true, color: PAL.primary },
        paragraph: { spacing: { before: 360, after: 160, line: 312 }, outlineLevel: 0 },
      },
      heading2: {
        run: { font: { ascii: "Times New Roman", eastAsia: "SimHei" }, size: 28, bold: true, color: PAL.primary },
        paragraph: { spacing: { before: 240, after: 120, line: 312 }, outlineLevel: 1 },
      },
    },
  },
  sections: [
    { // Section 1: cover, margin 0, no footer
      properties: { page: { size: pgSize, margin: { top: 0, bottom: 0, left: 0, right: 0 } } },
      children: buildCoverR1({
        title: "Solved Papers Audit 2022 and 2021",
        subtitle: "Five WPH11 papers checked line by line against the official mark schemes",
        englishLabel: "WPH11 QUALITY AUDIT",
        metaLines: [
          "Scope \u00b7 five published solved papers, 120 marked parts",
          "Reference \u00b7 mark schemes 2101, 2106, 2201, 2206, 2210",
          "Status \u00b7 read only, no changes made to any paper",
          "Date \u00b7 25 November 2026",
        ],
        footerLeft: "WPH11 solved paper project",
        footerRight: "audit of the 2022 and 2021 sessions",
        palette: {
          bg: PAL.coverBg, titleColor: PAL.coverTitle, subtitleColor: PAL.coverSubtitle,
          metaColor: PAL.coverMeta, accent: PAL.coverAccent, footerColor: PAL.coverFooter,
        },
      }),
    },
    { // Section 2: front matter (TOC), no visible page number (report scene allows this)
      properties: {
        type: SectionType.NEXT_PAGE,
        page: { size: pgSize, margin: pgMargin, pageNumbers: { start: 1, formatType: NumberFormat.UPPER_ROMAN } },
      },
      headers: { default: docHeader() },
      children: [
        new Paragraph({
          alignment: AlignmentType.CENTER,
          spacing: { before: 480, after: 360 },
          children: [new TextRun({ text: "Table of Contents", bold: true, size: 32, color: PAL.primary, font: { ascii: "Times New Roman", eastAsia: "SimHei" } })],
        }),
        new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-2" }),
        new Paragraph({
          spacing: { before: 200 },
          children: [new TextRun({
            text: "Note: This Table of Contents is generated via field codes. To ensure page number accuracy after editing, please right-click the TOC and select \"Update Field.\"",
            italics: true, size: 18, color: "888888", font: BODY_FONT,
          })],
        }),
        // No trailing PageBreak here: the body section below uses
        // SectionType.NEXT_PAGE, adding a PageBreak too would create a blank page.
      ],
    },
    { // Section 3: body, Arabic numerals from 1
      properties: {
        type: SectionType.NEXT_PAGE,
        page: { size: pgSize, margin: pgMargin, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } },
      },
      headers: { default: docHeader() },
      footers: { default: pageFooter() },
      children: bodyChildren,
    },
  ],
});

const OUT = "/home/z/my-project/download/WPH11-solved-papers-audit-2022-2021.docx";
Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(OUT, buf);
  console.log("written", OUT, buf.length, "bytes");
});
