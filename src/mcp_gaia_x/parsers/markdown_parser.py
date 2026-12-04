import re
import textwrap

import yaml  # type: ignore[import-untyped]

from ..models.criteria import (
    GaiaXAdmonition,
    GaiaXAssessmentMethod,
    GaiaXCriterion,
    GaiaXSubsection,
)


def extract_criteria(markdown_content: str) -> list[GaiaXCriterion]:

    pattern = r"```criteria\s*\n(.*?)\n```"

    blocks = re.findall(
        pattern,
        markdown_content,
        re.DOTALL
    )

    criteria = []

    for index, block in enumerate(blocks, start=1):

        try:
            data = yaml.safe_load(block)

            criterion = GaiaXCriterion.model_validate(data)

            criteria.append(criterion)

        except Exception as error:  # noqa: BLE001
            print(f"Error parsing criterion #{index}: {error}")

    return criteria


def extract_assessment_criteria(markdown_content:str) -> list[GaiaXAssessmentMethod]:
    # "## Title" (exactly two #) up to the next "## " or end of file.
    # "###" never matches because after "##" we require a space/tab, not another "#".
    section_pattern = re.compile(
        r"^##[ \t]+(?P<title>.+?)[ \t]*\n(?P<body>.*?)(?=^##[ \t]+|\Z)",
        re.MULTILINE | re.DOTALL,
    )

    # "### Title" up to the next "### " or end of the section body.
    subsection_pattern = re.compile(
        r"^###[ \t]+(?P<title>.+?)[ \t]*\n(?P<body>.*?)(?=^###[ \t]+|\Z)",
        re.MULTILINE | re.DOTALL,
    )

    # '!!!note "Optional title"' followed by 4-space-indented (or blank) lines.
    admonition_pattern= re.compile(
        r'^!!!(?P<kind>\w+)(?:[ \t]+"(?P<title>[^"]*)")?[ \t]*\n'
        r"(?P<content>(?:(?:[ \t]{4}.*|[ \t]*)\n)*)",
        re.MULTILINE,
    )

    criteria: list[GaiaXAssessmentMethod] = []

    for index, match in enumerate(section_pattern.finditer(markdown_content), start=1):
        try:
            body = match.group("body").rstrip() + "\n"

            # 1. admonitions
            notes = [
                GaiaXAdmonition(
                    kind=m.group("kind"),
                    title=m.group("title"),
                    content=textwrap.dedent(m.group("content")).strip(),
                )
                for m in admonition_pattern.finditer(body)
            ]
            body_no_notes = admonition_pattern.sub("", body)

            # 2. subsections (### ...)
            subsections = [
                GaiaXSubsection(
                    title=m.group("title"),
                    description=m.group("body").strip(),
                )
                for m in subsection_pattern.finditer(body_no_notes)
            ]

            # 3. description = everything before the first "###"
            first_sub = subsection_pattern.search(body_no_notes)
            description = (body_no_notes[: first_sub.start()] if first_sub else body_no_notes).strip()

            criteria.append(
                GaiaXAssessmentMethod(
                    assessment=match.group("title").strip(),
                    description=description,
                    notes=notes,
                    subsections=subsections,
                )
            )
        except Exception as error:  # noqa: BLE001
            print(f"Error parsing criterion #{index}: {error}")



    return criteria 