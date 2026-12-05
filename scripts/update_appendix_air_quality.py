"""Add air-quality code slides to Technical_Appendix and refresh its PDF.

- Renders two syntax-highlighted code images with Pygments.
- Duplicates the appendix code-slide layout for `air_quality.py` and
  `scripts/train_air_quality.py`.
- Expands the cover index to eight cards (adds the two air-quality entries and
  keeps the datasets source note).
- Updates the "slides 1-N" / test-count text and rebuilds the PDF companion with
  Pillow + pypdf (PowerPoint/LibreOffice are unavailable here).

The PPTX edits are idempotent; the PDF rebuild always regenerates all pages.
"""

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from pygments import highlight
from pygments.formatters import ImageFormatter
from pygments.lexers import PythonLexer
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
PPTX = ROOT / "presentation" / "Technical_Appendix.pptx"
PDF = ROOT / "presentation" / "Technical_Appendix.pdf"
FONTS = Path("C:/Windows/Fonts")
PPI = 192  # render pixels per inch; page is 13.333 x 7.5 in

INK = (18, 38, 64)
MUTED = (82, 100, 122)
BLUE = (23, 103, 174)
TEAL = (33, 130, 117)
SURFACE = (244, 247, 251)
WHITE = (255, 255, 255)
CODE_BG = "#F7FAFF"

MODULE_CODE = '''frame = pd.read_csv(path, sep=";", decimal=",")
frame = frame.dropna(axis=1, how="all")
frame = frame.dropna(how="all").drop_duplicates()
frame = frame.replace(-200, np.nan)          # -200 = missing
frame = frame.dropna(subset=["CO(GT)"])
cols = list(INTERPOLATED)                    # sensors + weather
frame[cols] = frame[cols].interpolate().ffill().bfill()
frame["Hour"] = frame["DateTime"].dt.hour
scores = bundle["model"].predict(encoded)
return np.clip(scores, 0.0, None)'''
MODULE_HL = [4, 5, 6, 7]

MODEL_CODE = '''x_train, x_test, y_train, y_test = train_test_split(
    features, target, test_size=0.2, shuffle=False)
model = GradientBoostingRegressor(random_state=42)
model.fit(x_train, y_train)
prediction = model.predict(x_test)
row = {"Test R2": r2_score(y_test, prediction),
       "MAE": mean_absolute_error(y_test, prediction)}
bundle = {"model": model, "feature_columns": FEATS}
joblib.dump(bundle, "models/air_quality_model.joblib")'''
MODEL_HL = [1, 2, 8]

QA_CODE = '''class CoreTests(unittest.TestCase):
    def test_cleaned_data_quality(self):
        self.assertEqual(self.data.shape, (20000, 17))
        self.assertEqual(int(self.data.isna().sum().sum()), 0)

    def test_invalid_category_and_ranges_are_rejected(self):
        with self.assertRaises(ProjectDataError):
            predict_scenarios(self.bundle, [row], self.options)

    def test_cleaned_air_quality_table(self):
        self.assertEqual(int(self.data.isna().sum().sum()), 0)

# python -m unittest discover -s tests -v  ->  19 passed'''
QA_HL = [3, 4, 10, 11]

SLIDES = [
    {
        "title": "Air-quality module: cleaning to a CO estimate",
        "subtitle": "The complementary series is cleaned and scored in its own module, separate from the road index",
        "code": MODULE_CODE, "hl": MODULE_HL,
        "bullets": [
            "Loads AirQualityUCI.csv",
            "Drops -200 markers, empty rows",
            "Interpolates sensor columns",
            "Scores CO(GT), clips negatives",
        ],
        "panel": "What it does",
        "file": "File: air_quality.py  \u00b7  input: Air-quality/AirQualityUCI.csv",
        "page": "7",
    },
    {
        "title": "Air-quality model: training on a time hold-out",
        "subtitle": "Four regressors on a chronological hold-out; the simplest booster is saved",
        "code": MODEL_CODE, "hl": MODEL_HL,
        "bullets": [
            "Chronological 80/20 hold-out",
            "Gradient Boosting: R2 0.8172",
            "RF overfits: 0.99 / 0.78",
            "Saved with 11-feature schema",
        ],
        "panel": "Why this model",
        "file": "File: scripts/train_air_quality.py  \u00b7  artifact: models/air_quality_model.joblib",
        "page": "8",
    },
]

CARDS = [
    (0, 0, "01", "Data cleaning", "clean.ipynb"),
    (0, 1, "02", "Leakage-safe split", "code.ipynb"),
    (1, 0, "03", "Model comparison", "code.ipynb"),
    (1, 1, "04", "Model persistence", "models/risk_model.joblib"),
    (2, 0, "05", "Runtime inference", "road_risk.py"),
    (2, 1, "06", "Automated QA", "tests/test_project.py"),
    (3, 0, "07", "Air-quality module", "air_quality.py"),
    (3, 1, "08", "Air-quality model", "scripts/train_air_quality.py"),
]


def code_image(code, highlights):
    formatter = ImageFormatter(
        style="friendly", font_name="Consolas", font_size=15, line_numbers=True,
        line_number_bg="#eef3fa", line_number_fg="#9aa7b5", line_number_border="#dce5ef",
        hl_lines=highlights, hl_color="#fff3b0", background_color=CODE_BG, image_pad=14, line_pad=4)
    return highlight(code, PythonLexer(), formatter)


def set_run(shape, text):
    runs = shape.text_frame.paragraphs[0].runs
    runs[0].text = text


def set_bullets(shape, items):
    frame = shape.text_frame
    frame.clear()
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        run = paragraph.add_run()
        run.text = "\u2022 " + item
        run.font.size = Pt(15)
        run.font.name = "Arial"
        run.font.color.rgb = RGBColor(*INK)


def duplicate_slide(presentation, source_index):
    source = presentation.slides[source_index]
    slide = presentation.slides.add_slide(source.slide_layout)
    for shape in list(slide.shapes):
        shape._element.getparent().remove(shape._element)
    for shape in source.shapes:
        slide.shapes._spTree.append(_copy(shape._element))
    return slide


def _copy(element):
    import copy
    return copy.deepcopy(element)


def find(slide, name):
    return next(shape for shape in slide.shapes if shape.name == name)


def build_slides(presentation):
    existing = set()
    for slide in presentation.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                existing.add(shape.text_frame.text.strip())
    if all(item["title"] in existing for item in SLIDES):
        return False
    for item in SLIDES:
        slide = duplicate_slide(presentation, 1)
        set_run(find(slide, "TextBox 2"), item["title"])
        set_run(find(slide, "TextBox 3"), item["subtitle"])
        set_run(find(slide, "TextBox 6"), item["panel"])
        set_bullets(find(slide, "TextBox 7"), item["bullets"])
        set_run(find(slide, "TextBox 8"), item["file"])
        set_run(find(slide, "TextBox 11"), item["page"])
        picture = find(slide, "Picture 4")
        left, top, width, height = picture.left, picture.top, picture.width, picture.height
        picture._element.getparent().remove(picture._element)
        blob = code_image(item["code"], item["hl"])
        image = Image.open(BytesIO(blob))
        ratio = image.width / image.height
        box_ratio = width / height
        if ratio > box_ratio:
            disp_w, disp_h = width, int(width / ratio)
        else:
            disp_h, disp_w = height, int(height * ratio)
        slide.shapes.add_picture(BytesIO(blob), left, top + (height - disp_h) // 2, width=disp_w, height=disp_h)
    return True


CARD_SHAPES = {
    1: ("Rounded Rectangle 4", "TextBox 5", "TextBox 6", "TextBox 7"),
    2: ("Rounded Rectangle 8", "TextBox 9", "TextBox 10", "TextBox 11"),
    3: ("Rounded Rectangle 12", "TextBox 13", "TextBox 14", "TextBox 15"),
    4: ("Rounded Rectangle 16", "TextBox 17", "TextBox 18", "TextBox 19"),
    5: ("Rounded Rectangle 20", "TextBox 21", "TextBox 22", "TextBox 23"),
    6: ("Rounded Rectangle 24", "TextBox 25", "TextBox 26", "TextBox 27"),
}


def refresh_qa_image(presentation):
    for slide in presentation.slides:
        texts = {shape.text_frame.text.strip() for shape in slide.shapes if shape.has_text_frame}
        if "Automated quality checks" not in texts:
            continue
        picture = next((shape for shape in slide.shapes if shape.shape_type == 13), None)
        if picture is None:
            return
        left, top, width, height = picture.left, picture.top, picture.width, picture.height
        picture._element.getparent().remove(picture._element)
        blob = code_image(QA_CODE, QA_HL)
        image = Image.open(BytesIO(blob))
        ratio = image.width / image.height
        box_ratio = width / height
        if ratio > box_ratio:
            disp_w, disp_h = width, int(width / ratio)
        else:
            disp_h, disp_w = height, int(height * ratio)
        slide.shapes.add_picture(BytesIO(blob), left, top + (height - disp_h) // 2, width=disp_w, height=disp_h)
        return


def relayout_cover(presentation):
    slide = presentation.slides[0]
    for row, col, number, title, file_name in CARDS:
        x = 0.67 if col == 0 else 6.67
        y = 2.42 + row * 0.97
        key = int(number)
        if key in CARD_SHAPES:
            rect_name, number_name, title_name, file_shape = CARD_SHAPES[key]
            _place(find(slide, rect_name), x, y, 5.75, 0.82)
            _place(find(slide, number_name), x + 0.21, y + 0.10, 0.62, 0.5)
            _place(find(slide, title_name), x + 0.95, y + 0.06, 4.58, 0.34)
            _place(find(slide, file_shape), x + 0.95, y + 0.45, 4.58, 0.3)
            size_runs(find(slide, number_name), 22)
            size_runs(find(slide, title_name), 16)
            size_runs(find(slide, file_shape), 13)
        else:
            rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(5.75), Inches(0.82))
            rect.fill.solid()
            rect.fill.fore_color.rgb = RGBColor(*SURFACE)
            rect.line.fill.background()
            rect.shadow.inherit = False
            _add_text(slide, number, x + 0.21, y + 0.10, 0.62, 0.5, 22, BLUE, True)
            _add_text(slide, title, x + 0.95, y + 0.06, 4.58, 0.34, 16, INK, True)
            _add_text(slide, file_name, x + 0.95, y + 0.45, 4.58, 0.3, 13, MUTED, False)


def _place(shape, x, y, w, h):
    shape.left, shape.top, shape.width, shape.height = Inches(x), Inches(y), Inches(w), Inches(h)


def _add_text(slide, text, x, y, w, h, size, color, bold):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    run = box.text_frame.paragraphs[0].add_run()
    run.text = text
    run.font.size = Pt(size); run.font.name = "Arial"; run.font.bold = bold; run.font.color.rgb = RGBColor(*color)
    return box


def size_runs(shape, size):
    for paragraph in shape.text_frame.paragraphs:
        for run in paragraph.runs:
            run.font.size = Pt(size)


def replace_texts(presentation):
    for slide in presentation.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.text = (run.text.replace("13 behavioral tests", "19 behavioral tests")
                                        .replace("filters, scenario, recovery", "filters, scenarios, air quality")
                                        .replace("Slides 1-12", "Slides 1-13")
                                        .replace("slides 1-12", "slides 1-13"))


def update_file_line(presentation):
    set_run(find(presentation.slides[1], "TextBox 8"),
            "Source: roads_dataset/  \u00b7  File: clean.ipynb  \u00b7  output: roads_dataset_cleaned.csv")


# ---------------------------------------------------------------- PDF rebuild
def font(size, bold=False):
    return ImageFont.truetype(str(FONTS / ("arialbd.ttf" if bold else "arial.ttf")), int(round(size * PPI / 72)))


def page_canvas():
    image = Image.new("RGB", (int(13.3333 * PPI), int(7.5 * PPI)), WHITE)
    return image, ImageDraw.Draw(image)


def put(draw, x, y, text, pt, color, bold=False, anchor="la"):
    draw.text((x * PPI, y * PPI), text, font=font(pt, bold), fill=color, anchor=anchor)


def extract_code_image(slide):
    for shape in slide.shapes:
        if shape.shape_type == 13:
            return Image.open(BytesIO(shape.image.blob)).convert("RGB")
    return None


def render_cover(presentation):
    image, draw = page_canvas()
    put(draw, 0.67, 0.29, "DEPI / AI & DATA SCIENCE / ROAD RISK STUDIO", 11, BLUE, True)
    put(draw, 0.67, 1.0, "Technical appendix", 32, INK, True)
    put(draw, 0.67, 1.69, "The code behind the slides - open only if the panel asks for code", 17, MUTED)
    for row, col, number, title, file_name in CARDS:
        x = 0.67 if col == 0 else 6.67
        y = 2.42 + row * 0.97
        draw.rounded_rectangle([x * PPI, y * PPI, (x + 5.75) * PPI, (y + 0.82) * PPI], radius=10, fill=SURFACE)
        put(draw, x + 0.21, y + 0.10, number, 22, BLUE, True)
        put(draw, x + 0.95, y + 0.08, title, 16, INK, True)
        put(draw, x + 0.95, y + 0.47, file_name, 13, MUTED)
    put(draw, 0.67, 6.31, "Present slides 1-13. Use this section only to answer a direct code question.", 12, BLUE, True)
    put(draw, 0.67, 6.77, "Source: original project files in this repository. Slides 1-13 remain the main defense.", 10, MUTED)
    return image


def render_code_page(slide, code_image):
    image, draw = page_canvas()
    put(draw, 0.67, 0.29, "DEPI / AI & DATA SCIENCE / ROAD RISK STUDIO", 11, BLUE, True)
    put(draw, 0.67, 0.77, find(slide, "TextBox 2").text_frame.text, 30, INK, True)
    put(draw, 0.67, 1.52, find(slide, "TextBox 3").text_frame.text, 16, MUTED)
    box = (0.67, 2.33, 7.79, 2.68)
    if code_image is not None:
        ratio = code_image.width / code_image.height
        box_ratio = box[2] / box[3]
        if ratio > box_ratio:
            w, h = box[2], box[2] / ratio
        else:
            h, w = box[3], box[3] * ratio
        resized = code_image.resize((int(w * PPI), int(h * PPI)))
        image.paste(resized, (int(box[0] * PPI), int((box[1] + (box[3] - h) / 2) * PPI)))
    draw.rounded_rectangle([8.71 * PPI, 2.33 * PPI, (8.71 + 3.96) * PPI, (2.33 + 3.75) * PPI], radius=12, fill=SURFACE)
    put(draw, 8.94, 2.56, find(slide, "TextBox 6").text_frame.text, 18, TEAL, True)
    y = 3.0
    for paragraph in find(slide, "TextBox 7").text_frame.paragraphs:
        text = "".join(run.text for run in paragraph.runs)
        if text.strip():
            put(draw, 8.94, y, text, 15, INK)
            y += 0.42
    put(draw, 0.67, 6.31, find(slide, "TextBox 8").text_frame.text, 11, BLUE, True)
    put(draw, 0.67, 6.77, "Source: original project files in this repository. Slides 1-13 remain the main defense.", 10, MUTED)
    put(draw, 12.08, 7.02, find(slide, "TextBox 11").text_frame.text, 11, MUTED)
    return image


def rebuild_pdf(presentation):
    writer = PdfWriter()
    writer.add_page(_image_page(render_cover(presentation)))
    for index in range(1, len(presentation.slides)):
        slide = presentation.slides[index]
        writer.add_page(_image_page(render_code_page(slide, extract_code_image(slide))))
    with PDF.open("wb") as handle:
        writer.write(handle)


def _image_page(image):
    buffer = BytesIO()
    image.save(buffer, "PDF", resolution=PPI)
    buffer.seek(0)
    return PdfReader(buffer).pages[0]


def main():
    presentation = Presentation(PPTX)
    added = build_slides(presentation)
    if added:
        relayout_cover(presentation)
    refresh_qa_image(presentation)
    update_file_line(presentation)
    replace_texts(presentation)
    presentation.save(PPTX)
    rebuild_pdf(presentation)
    print(f"Air-quality slides {'inserted' if added else 'already present'}; deck has {len(presentation.slides)} slides; PDF rebuilt.")


if __name__ == "__main__":
    main()
