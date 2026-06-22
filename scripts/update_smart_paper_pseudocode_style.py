from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"D:\BaiduNetdiskDownload\intelligent_exam")
ASSET_DIR = ROOT / "docs" / "论文二次修订素材"
SMART_PSEUDO_PNG = ASSET_DIR / "round5_smart_paper_logic.png"
DOC_PATHS = [
    ROOT / "面向智慧课堂的智能题库系统设计与实现_老师批注二次修订版_智能组卷补充版.docx",
    ROOT / "面向智慧课堂的智能题库系统设计与实现_第五章角色重构格式规范版.docx",
]


def load_font(size: int, bold: bool = False):
    candidates = [
        Path(r"C:\Windows\Fonts\msyhbd.ttc") if bold else Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\msyhbd.ttf") if bold else Path(r"C:\Windows\Fonts\msyh.ttf"),
        Path(r"C:\Windows\Fonts\simhei.ttf") if bold else Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def draw_wrapped_text(draw, text: str, font, x: int, y: int, width: int, fill: str, line_gap: float = 1.55) -> int:
    line_height = int(font.size * line_gap)
    current_y = y
    for raw_line in text.splitlines():
        if not raw_line:
            current_y += line_height
            continue
        buffer = ""
        for char in raw_line:
            candidate = buffer + char
            bbox = draw.textbbox((0, 0), candidate, font=font)
            if bbox[2] - bbox[0] <= width:
                buffer = candidate
            else:
                draw.text((x, current_y), buffer, font=font, fill=fill)
                current_y += line_height
                buffer = char
        if buffer:
            draw.text((x, current_y), buffer, font=font, fill=fill)
            current_y += line_height
    return current_y


def create_code_image(filename: str, title: str, code: str) -> Path:
    width = 1700
    padding = 48
    title_font = load_font(30, bold=True)
    code_font = load_font(24)

    temp = Image.new("RGB", (width, 2800), "#F8FAFC")
    draw = ImageDraw.Draw(temp)
    body_top = padding + 72
    end_y = draw_wrapped_text(draw, code, code_font, padding, body_top, width - padding * 2, "#1F2937")
    height = end_y + padding

    image = Image.new("RGB", (width, height), "#F8FAFC")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((18, 18, width - 18, height - 18), radius=24, outline="#CBD5E1", width=3, fill="#F8FAFC")
    draw.rounded_rectangle((30, 30, width - 30, 100), radius=18, fill="#E2E8F0")
    draw.text((padding, 46), title, font=title_font, fill="#0F172A")
    draw_wrapped_text(draw, code, code_font, padding, body_top, width - padding * 2, "#1F2937")

    output = ASSET_DIR / filename
    image.save(output)
    return output


def clear_paragraph(paragraph) -> None:
    p = paragraph._element
    for child in list(p):
        if child.tag != qn("w:pPr"):
            p.remove(child)


def replace_paragraph_with_image(paragraph, image_path: Path, width_cm: float = 14.8) -> None:
    clear_paragraph(paragraph)
    run = paragraph.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def build_smart_paper_pseudo() -> Path:
    pseudo = """public SmartPaperPreview generateSmartPaperPreview(SmartPaperRequest request) {
    // 校验学科、班级、覆盖规则、总分和考试时长
    validateSmartPaperRequest(request);
    Map<Long, KnowledgePointMastery> masteryMap = buildKnowledgePointMasteryMap(
        loadClassAnswerRecords(request.getSubjectId(), request.getTargetClassId())
    );
    // 根据班级历史作答结果生成知识点掌握度映射

    List<PaperQuestionDraft> paperQuestions = new ArrayList<>();
    for (CoverageRule rule : request.getCoverageRules()) {
        Integer targetDifficulty = calculateTargetDifficulty(
            masteryMap.get(rule.getKnowledgePointId())
        );
        List<Question> candidates = listCandidateQuestions(
            request.getSubjectId(), rule.getKnowledgePointId(), targetDifficulty
        );
        paperQuestions.addAll(selectQuestionsByRule(
            candidates, rule.getQuestionCount(), rule.getScorePerQuestion()
        ));
        // 按覆盖规则完成候选筛选、题量控制和分值装配
    }

    verifyPaperMetrics(paperQuestions, request.getTotalScore(), request.getDurationMinutes());
    return buildSmartPaperPreview(paperQuestions);
    // 输出试卷预览结果，供教师确认后保存
}"""
    return create_code_image("round5_smart_paper_logic.png", "智能组卷关键处理逻辑", pseudo)


def replace_in_doc(doc_path: Path, image_path: Path) -> None:
    doc = Document(str(doc_path))
    target_index = None
    for i, paragraph in enumerate(doc.paragraphs):
        if "智能组卷关键处理逻辑" in paragraph.text:
            target_index = i
            break
    if target_index is None:
        raise RuntimeError(f"未在文档中找到智能组卷图题: {doc_path}")

    image_para = doc.paragraphs[target_index - 1]
    replace_paragraph_with_image(image_para, image_path, width_cm=14.8)
    doc.save(str(doc_path))


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    image_path = build_smart_paper_pseudo()
    for doc_path in DOC_PATHS:
        replace_in_doc(doc_path, image_path)
        print(f"updated: {doc_path}")
    print(f"image: {image_path}")


if __name__ == "__main__":
    main()
