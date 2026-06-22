import fs from 'node:fs';
import path from 'node:path';
import {
  AlignmentType,
  BorderStyle,
  Document,
  HeadingLevel,
  Packer,
  PageBreak,
  Paragraph,
  ShadingType,
  Table,
  TableCell,
  TableLayoutType,
  TableRow,
  TextRun,
  WidthType,
} from 'docx';

const rootDir = process.cwd();
const inputPath = path.resolve(rootDir, 'docs', '基于Spring Boot与Vue3的智能题库系统设计与实现_仿写稿.md');
const outputPath = path.resolve(rootDir, 'docs', '基于Spring Boot与Vue3的智能题库系统设计与实现.docx');
const content = fs.readFileSync(inputPath, 'utf8');

function splitTableRow(line) {
  return line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((cell) => cell.trim());
}

function isSeparatorRow(cells) {
  return cells.every((cell) => /^:?-{3,}:?$/.test(cell));
}

function parseMarkdown(markdown) {
  const lines = markdown.replace(/^\uFEFF/, '').split(/\r?\n/);
  const items = [];
  let paragraphLines = [];
  let codeLines = [];
  let tableLines = [];
  let inCode = false;

  const flushParagraph = () => {
    if (!paragraphLines.length) return;
    const text = paragraphLines.join('').trim();
    if (!text) {
      paragraphLines = [];
      return;
    }
    if (/^\[此处插入.+\]$/.test(text)) {
      items.push({ type: 'placeholder', text });
    } else {
      items.push({ type: 'paragraph', text });
    }
    paragraphLines = [];
  };

  const flushTable = () => {
    if (!tableLines.length) return;
    const rows = tableLines.map(splitTableRow);
    tableLines = [];
    if (!rows.length) return;
    const headers = rows[0];
    const body = rows.slice(1);
    const dataRows = body.length && isSeparatorRow(body[0]) ? body.slice(1) : body;
    items.push({ type: 'table', headers, rows: dataRows });
  };

  for (const rawLine of lines) {
    const line = rawLine ?? '';
    const trimmed = line.trim();

    if (line.startsWith('```')) {
      flushParagraph();
      flushTable();
      if (inCode) {
        items.push({ type: 'code', lines: [...codeLines] });
        codeLines = [];
        inCode = false;
      } else {
        inCode = true;
      }
      continue;
    }

    if (inCode) {
      codeLines.push(line);
      continue;
    }

    if (trimmed === '[[PAGE_BREAK]]') {
      flushParagraph();
      flushTable();
      items.push({ type: 'pageBreak' });
      continue;
    }

    if (trimmed === '[[TOC]]') {
      flushParagraph();
      flushTable();
      items.push({ type: 'toc' });
      continue;
    }

    if (/^#{1,4}\s+/.test(line)) {
      flushParagraph();
      flushTable();
      const match = line.match(/^(#{1,4})\s+(.+)$/);
      items.push({ type: 'heading', level: match[1].length, text: match[2].trim() });
      continue;
    }

    if (/^\|.*\|$/.test(trimmed)) {
      flushParagraph();
      tableLines.push(trimmed);
      continue;
    }

    if (trimmed === '') {
      flushParagraph();
      flushTable();
      continue;
    }

    paragraphLines.push(trimmed);
  }

  flushParagraph();
  flushTable();
  if (codeLines.length) {
    items.push({ type: 'code', lines: [...codeLines] });
  }
  return items;
}

function createTextParagraph(text, options = {}) {
  const isKeyword = text.startsWith('关键词：') || text.startsWith('Key words:');
  const isFormula = text.startsWith('`') && text.endsWith('`');
  const paragraphText = isFormula ? text.slice(1, -1) : text;
  return new Paragraph({
    alignment: options.alignment ?? AlignmentType.JUSTIFIED,
    indent: options.indent ?? (isKeyword || isFormula ? undefined : { firstLine: 420 }),
    spacing: options.spacing ?? { before: 0, after: 180, line: 420 },
    children: [
      new TextRun({
        text: paragraphText,
        bold: options.bold ?? false,
        italics: options.italics ?? false,
        font: options.font,
        size: options.size,
        color: options.color ?? '111111',
      }),
    ],
  });
}

function createHeading(item, isFirstTitle) {
  if (isFirstTitle) {
    return new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 240, after: 360, line: 420 },
      children: [new TextRun({ text: item.text, bold: true, size: 40, color: '000000', font: 'SimSun' })],
    });
  }

  const headingMap = { 1: HeadingLevel.HEADING_1, 2: HeadingLevel.HEADING_2, 3: HeadingLevel.HEADING_3, 4: HeadingLevel.HEADING_4 };
  return new Paragraph({
    heading: headingMap[item.level] ?? HeadingLevel.HEADING_4,
    spacing: item.level === 1 ? { before: 240, after: 220 } : item.level === 2 ? { before: 220, after: 180 } : { before: 180, after: 120 },
    children: [new TextRun({ text: item.text, bold: true, color: '000000', font: 'SimSun' })],
  });
}

function createPlaceholder(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 180, line: 360 },
    children: [new TextRun({ text, bold: true, italics: true, color: '8B5E00' })],
  });
}

function createCodeBlock(lines) {
  const border = { style: BorderStyle.SINGLE, size: 1, color: 'D6DCE5' };
  const safeLines = lines.length ? lines : [''];
  return new Table({
    width: { size: 9026, type: WidthType.DXA },
    columnWidths: [9026],
    layout: TableLayoutType.FIXED,
    rows: [
      new TableRow({
        children: [
          new TableCell({
            width: { size: 9026, type: WidthType.DXA },
            borders: { top: border, bottom: border, left: border, right: border },
            shading: { fill: 'F5F7FA', type: ShadingType.CLEAR },
            margins: { top: 120, bottom: 120, left: 140, right: 140 },
            children: safeLines.map((line) => new Paragraph({
              spacing: { before: 0, after: 0, line: 280 },
              children: [new TextRun({ text: line.length ? line : ' ', font: 'Courier New', size: 19, color: '1F2937' })],
            })),
          }),
        ],
      }),
    ],
  });
}

function createTable(item) {
  const border = { style: BorderStyle.SINGLE, size: 1, color: 'C8D2E1' };
  const headers = item.headers ?? [];
  const rows = item.rows ?? [];
  const count = Math.max(headers.length, 1);
  const tableWidth = 9026;
  const columnWidth = Math.floor(tableWidth / count);
  const columnWidths = Array.from({ length: count }, () => columnWidth);

  const makeCell = (text, isHeader = false) => new TableCell({
    width: { size: columnWidth, type: WidthType.DXA },
    borders: { top: border, bottom: border, left: border, right: border },
    shading: isHeader ? { fill: 'EAF1FB', type: ShadingType.CLEAR } : undefined,
    margins: { top: 80, bottom: 80, left: 100, right: 100 },
    children: [new Paragraph({
      alignment: isHeader ? AlignmentType.CENTER : AlignmentType.LEFT,
      spacing: { before: 0, after: 0, line: 300 },
      children: [new TextRun({ text: text || ' ', bold: isHeader, color: '1F2937' })],
    })],
  });

  return new Table({
    width: { size: tableWidth, type: WidthType.DXA },
    columnWidths,
    layout: TableLayoutType.FIXED,
    rows: [
      new TableRow({ children: headers.map((cell) => makeCell(cell, true)) }),
      ...rows.map((row) => new TableRow({ children: headers.map((_, idx) => makeCell(row[idx] ?? '', false)) })),
    ],
  });
}

function createTocParagraph(text, level) {
  const left = level === 1 ? 0 : level === 2 ? 420 : 840;
  return new Paragraph({
    spacing: { before: 0, after: 90, line: 360 },
    indent: { left },
    children: [new TextRun({ text, color: '222222' })],
  });
}

const items = parseMarkdown(content);
const tocEntries = items.filter((item) => item.type === 'heading').slice(1).filter((item) => item.level <= 3);
const children = [];
let firstHeadingSeen = false;

for (const item of items) {
  if (item.type === 'heading') {
    children.push(createHeading(item, !firstHeadingSeen));
    firstHeadingSeen = true;
    continue;
  }
  if (item.type === 'paragraph') {
    children.push(createTextParagraph(item.text));
    continue;
  }
  if (item.type === 'placeholder') {
    children.push(createPlaceholder(item.text));
    continue;
  }
  if (item.type === 'code') {
    children.push(createCodeBlock(item.lines));
    children.push(new Paragraph({ spacing: { after: 180 } }));
    continue;
  }
  if (item.type === 'table') {
    children.push(createTable(item));
    children.push(new Paragraph({ spacing: { after: 180 } }));
    continue;
  }
  if (item.type === 'toc') {
    tocEntries.forEach((entry) => children.push(createTocParagraph(entry.text, entry.level)));
    children.push(new Paragraph({ spacing: { after: 180 } }));
    continue;
  }
  if (item.type === 'pageBreak') {
    children.push(new Paragraph({ children: [new PageBreak()] }));
  }
}

const doc = new Document({
  styles: {
    default: {
      document: {
        run: { font: 'SimSun', size: 24, color: '111111' },
      },
    },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'SimSun', size: 32, bold: true, color: '000000' }, paragraph: { spacing: { before: 240, after: 220 }, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'SimSun', size: 30, bold: true, color: '000000' }, paragraph: { spacing: { before: 220, after: 180 }, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'SimSun', size: 28, bold: true, color: '000000' }, paragraph: { spacing: { before: 180, after: 120 }, outlineLevel: 2 } },
      { id: 'Heading4', name: 'Heading 4', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: 'SimSun', size: 26, bold: true, color: '000000' }, paragraph: { spacing: { before: 160, after: 100 }, outlineLevel: 3 } },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
      },
    },
    children,
  }],
});

const buffer = await Packer.toBuffer(doc);
fs.writeFileSync(outputPath, buffer);
console.log(`Generated: ${outputPath}`);
