"""report: a finished attempt -> PDF with the level and every answer."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from fpdf import FPDF

from deskmate.levels import LEVELS
from deskmate.models import Question

LABELS = {
    'en': {
        'title': 'Level test result',
        'level': 'Level',
        'student': 'Student',
        'test': 'Test',
        'date': 'Date',
        'score': 'Score',
        'right': '{right} of {total} right',
        'answers': 'Answers',
        'yours': 'your answer',
        'caption': '{school}: your level is {level}, {right} of {total} right.',
    },
    'uk': {
        'title': 'Результат тесту рівня',
        'level': 'Рівень',
        'student': 'Учень',
        'test': 'Тест',
        'date': 'Дата',
        'score': 'Результат',
        'right': '{right} з {total} правильно',
        'answers': 'Відповіді',
        'yours': 'ваша відповідь',
        'caption': '{school}: ваш рівень {level}, {right} з {total} правильно.',
    },
}
MONTHS = {
    'en': ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
           'November', 'December'),
    'uk': ('січня', 'лютого', 'березня', 'квітня', 'травня', 'червня', 'липня', 'серпня', 'вересня', 'жовтня',
           'листопада', 'грудня'),
}

INK = (19, 26, 38)
MUTED = (90, 100, 115)
LINE = (226, 229, 235)
SOFT = (240, 242, 246)
RIGHT = (21, 128, 61)
WRONG = (185, 28, 28)
WHITE = (255, 255, 255)

# A4 in mm
WIDTH = 210
MARGIN = 18
BODY = WIDTH - 2 * MARGIN


@dataclass(frozen=True)
class Report:
    school: str
    accent: str                  # '#rrggbb'
    student: str
    test: str
    finished_at: datetime
    right: int
    level: str
    questions: list[Question]
    choices: dict[int, str]      # question id -> the student's option key


def rgb(color: str) -> tuple[int, int, int]:
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def tint(color: tuple[int, int, int], share: float) -> tuple[int, int, int]:
    # the colour mixed with white; share 1 is the colour itself
    return tuple(round(c * share + 255 * (1 - share)) for c in color)


def pdf_name(slug: str, level: str) -> str:
    return f'{slug}-level-{level}.pdf'


def caption(report: Report, lang: str) -> str:
    return LABELS[lang]['caption'].format(school=report.school, level=report.level, right=report.right,
                                          total=len(report.questions))


def render(report: Report, lang: str, font: Path) -> bytes:
    t = LABELS[lang]
    accent = rgb(report.accent)
    pdf = FPDF(format='A4')
    pdf.set_margins(MARGIN, MARGIN, MARGIN)
    pdf.set_auto_page_break(True, MARGIN)
    pdf.add_font('Inter', '', font, variations={'wght': 400})
    pdf.add_font('Inter', 'B', font, variations={'wght': 700})
    pdf.set_title(f'{t["title"]}: {report.level}')
    pdf.add_page()

    pdf.set_fill_color(*accent)
    pdf.rect(0, 0, WIDTH, 40, style='F')
    pdf.set_text_color(*WHITE)
    pdf.set_xy(MARGIN, 13)
    pdf.set_font('Inter', 'B', 18)
    pdf.cell(BODY, 9, report.school)
    pdf.set_xy(MARGIN, 23)
    pdf.set_font('Inter', '', 11)
    pdf.cell(BODY, 6, t['title'])

    # the level on the left, the facts on the right
    top = 52
    pdf.set_draw_color(*LINE)
    pdf.set_fill_color(*tint(accent, 0.1))
    pdf.rect(MARGIN, top, 44, 34, style='F', round_corners=True, corner_radius=4)
    pdf.set_text_color(*MUTED)
    pdf.set_font('Inter', '', 9)
    pdf.set_xy(MARGIN, top + 5)
    pdf.cell(44, 4, t['level'], align='C')
    pdf.set_text_color(*accent)
    pdf.set_font('Inter', 'B', 34)
    pdf.set_xy(MARGIN, top + 12)
    pdf.cell(44, 16, report.level, align='C')

    total = len(report.questions)
    month = MONTHS[lang][report.finished_at.month - 1]
    facts = [
        (t['student'], report.student),
        (t['test'], report.test),
        (t['date'], f'{report.finished_at.day} {month} {report.finished_at.year}'),
        (t['score'], t['right'].format(right=report.right, total=total)),
    ]
    for row, (label, value) in enumerate(facts):
        pdf.set_xy(MARGIN + 54, top + 1 + row * 8.5)
        pdf.set_text_color(*MUTED)
        pdf.set_font('Inter', '', 10)
        pdf.cell(26, 6, label)
        pdf.set_text_color(*INK)
        pdf.set_font('Inter', 'B', 10)
        pdf.cell(BODY - 80, 6, value)

    # the CEFR scale up to the level, each step a shade deeper
    top = 96
    gap = 3
    step = (BODY - gap * (len(LEVELS) - 1)) / len(LEVELS)
    reached = LEVELS.index(report.level)
    for i, name in enumerate(LEVELS):
        x = MARGIN + i * (step + gap)
        fill = tint(accent, 0.25 + 0.75 * (i + 1) / (reached + 1)) if i <= reached else SOFT
        pdf.set_fill_color(*fill)
        pdf.rect(x, top, step, 9, style='F', round_corners=True, corner_radius=2)
        pdf.set_xy(x, top)
        pdf.set_text_color(*(WHITE if i == reached else INK if i < reached else MUTED))
        pdf.set_font('Inter', 'B' if i == reached else '', 10)
        pdf.cell(step, 9, name, align='C')

    pdf.set_xy(MARGIN, 118)
    pdf.set_text_color(*INK)
    pdf.set_font('Inter', 'B', 13)
    pdf.cell(BODY, 8, t['answers'], new_x='LMARGIN', new_y='NEXT')
    pdf.set_draw_color(*LINE)
    pdf.line(MARGIN, pdf.get_y() + 1, WIDTH - MARGIN, pdf.get_y() + 1)
    pdf.ln(5)

    for q in report.questions:
        choice = report.choices.get(q.id)
        right = choice == q.correct
        pdf.set_text_color(*(RIGHT if right else WRONG))
        pdf.set_font('Inter', 'B', 10)
        pdf.cell(10, 6, f'{q.number}.')
        pdf.set_text_color(*INK)
        pdf.multi_cell(BODY - 10, 6, q.text, new_x='LMARGIN', new_y='NEXT')
        # the options run in a line and wrap between each other; a long one gets a line of its own.
        # the right one is green, a wrong choice red
        left = MARGIN + 10
        pdf.set_x(left)
        for key, option in q.options.items():
            if key == q.correct:
                color, style, text = RIGHT, 'B', f'{key}. {option} ✓'
            elif key == choice:
                color, style, text = WRONG, 'B', f'{key}. {option} ✗ ({t["yours"]})'
            else:
                color, style, text = MUTED, '', f'{key}. {option}'
            pdf.set_text_color(*color)
            pdf.set_font('Inter', style, 10)
            width = pdf.get_string_width(text) + 1
            if width > WIDTH - MARGIN - left:
                if pdf.get_x() > left:
                    pdf.ln(5.5)
                pdf.set_x(left)
                pdf.multi_cell(WIDTH - MARGIN - left, 5.5, text, new_x='LMARGIN', new_y='NEXT')
                pdf.set_x(left)
                continue
            if pdf.get_x() + width > WIDTH - MARGIN:
                pdf.ln(5.5)
                pdf.set_x(left)
            pdf.cell(width, 5.5, text)
            pdf.set_x(pdf.get_x() + 5)
        if pdf.get_x() > left:
            pdf.ln(5.5)
        pdf.ln(3)

    return bytes(pdf.output())
