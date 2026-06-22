import fs from 'node:fs';
import path from 'node:path';
import {
  AlignmentType,
  BorderStyle,
  Document,
  HeadingLevel,
  Packer,
  Paragraph,
  ShadingType,
  Table,
  TableCell,
  TableRow,
  TextRun,
  WidthType,
} from 'docx';

const rootDir = process.cwd();
const inputPath = path.resolve(rootDir, 'docs', '系统详细实现_章节.md');
const outputName = process.argv[2] || '系统详细实现_章节.docx';
const outputPath = path.resolve(rootDir, outputName);

const content = fs.readFileSync(inputPath, 'utf8');

function parseMarkdown(markdown) {
  const lines = markdown.replace(/^\uFEFF/, '').split(/\r?\n/);
  const items = [];
  let paragraphLines = [];
  let codeLines = [];
  let inCode = false;

  const flushParagraph = () => {
    if (!paragraphLines.length) return;
    const text = paragraphLines.join('').trim();
    if (text) {
      if (/^\[此处插入.+\]$/.test(text)) {
        items.push({ type: 'placeholder', text });
      } else {
        items.push({ type: 'paragraph', text });
      }
    }
    paragraphLines = [];
  };

  for (const rawLine of lines) {
    const line = rawLine ?? '';

    if (line.startsWith('```')) {
      flushParagraph();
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

    if (/^#{1,3}\s+/.test(line)) {
      flushParagraph();
      const match = line.match(/^(#{1,3})\s+(.+)$/);
      items.push({
        type: 'heading',
        level: match[1].length,
        text: match[2].trim(),
      });
      continue;
    }

    if (line.trim() === '') {
      flushParagraph();
      continue;
    }

    paragraphLines.push(line.trim());
  }

  flushParagraph();

  if (codeLines.length) {
    items.push({ type: 'code', lines: [...codeLines] });
  }

  return items;
}

function createHeading(item) {
  const headingMap = {
    1: HeadingLevel.HEADING_1,
    2: HeadingLevel.HEADING_2,
    3: HeadingLevel.HEADING_3,
  };

  const isTitle = item.level === 1;
  return new Paragraph({
    heading: headingMap[item.level] ?? HeadingLevel.HEADING_3,
    alignment: isTitle ? AlignmentType.CENTER : AlignmentType.LEFT,
    spacing: isTitle
      ? { before: 120, after: 280 }
      : item.level === 2
        ? { before: 220, after: 180 }
        : { before: 180, after: 120 },
    children: [
      new TextRun({
        text: item.text,
        bold: true,
        color: '000000',
      }),
    ],
  });
}

function createParagraph(text) {
  return new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    indent: { firstLine: 420 },
    spacing: { before: 0, after: 180, line: 420 },
    children: [
      new TextRun({
        text,
        color: '111111',
      }),
    ],
  });
}

function createPlaceholder(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 120, after: 180, line: 360 },
    children: [
      new TextRun({
        text,
        bold: true,
        italics: true,
        color: '8B5E00',
      }),
    ],
  });
}

function createCodeBlock(lines) {
  const border = { style: BorderStyle.SINGLE, size: 1, color: 'D6DCE5' };
  const safeLines = lines.length ? lines : [''];

  return new Table({
    width: { size: 9026, type: WidthType.DXA },
    columnWidths: [9026],
    rows: [
      new TableRow({
        children: [
          new TableCell({
            width: { size: 9026, type: WidthType.DXA },
            borders: { top: border, bottom: border, left: border, right: border },
            shading: { fill: 'F5F7FA', type: ShadingType.CLEAR },
            margins: { top: 120, bottom: 120, left: 140, right: 140 },
            children: safeLines.map((line) =>
              new Paragraph({
                spacing: { before: 0, after: 0, line: 280 },
                children: [
                  new TextRun({
                    text: line.length ? line : ' ',
                    font: 'Courier New',
                    size: 19,
                    color: '1F2937',
                  }),
                ],
              }),
            ),
          }),
        ],
      }),
    ],
  });
}

const items = parseMarkdown(content);
const children = [];

for (const item of items) {
  if (item.type === 'heading') {
    children.push(createHeading(item));
    continue;
  }
  if (item.type === 'paragraph') {
    children.push(createParagraph(item.text));
    continue;
  }
  if (item.type === 'placeholder') {
    children.push(createPlaceholder(item.text));
    continue;
  }
  if (item.type === 'code') {
    children.push(createCodeBlock(item.lines));
    children.push(new Paragraph({ spacing: { after: 180 } }));
  }
}

const doc = new Document({
  styles: {
    default: {
      document: {
        run: {
          font: 'SimSun',
          size: 24,
          color: '111111',
        },
      },
    },
    paragraphStyles: [
      {
        id: 'Heading1',
        name: 'Heading 1',
        basedOn: 'Normal',
        next: 'Normal',
        quickFormat: true,
        run: { font: 'SimSun', size: 34, bold: true, color: '000000' },
        paragraph: { spacing: { before: 120, after: 280 }, outlineLevel: 0 },
      },
      {
        id: 'Heading2',
        name: 'Heading 2',
        basedOn: 'Normal',
        next: 'Normal',
        quickFormat: true,
        run: { font: 'SimSun', size: 30, bold: true, color: '000000' },
        paragraph: { spacing: { before: 220, after: 180 }, outlineLevel: 1 },
      },
      {
        id: 'Heading3',
        name: 'Heading 3',
        basedOn: 'Normal',
        next: 'Normal',
        quickFormat: true,
        run: { font: 'SimSun', size: 28, bold: true, color: '000000' },
        paragraph: { spacing: { before: 180, after: 120 }, outlineLevel: 2 },
      },
    ],
  },
  sections: [
    {
      properties: {
        page: {
          size: {
            width: 11906,
            height: 16838,
          },
          margin: {
            top: 1440,
            right: 1440,
            bottom: 1440,
            left: 1440,
          },
        },
      },
      children,
    },
  ],
});

const buffer = await Packer.toBuffer(doc);
fs.writeFileSync(outputPath, buffer);
console.log(`Generated: ${outputPath}`);

