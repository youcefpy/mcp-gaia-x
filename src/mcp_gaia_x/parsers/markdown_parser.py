import re

import yaml

from ..models.criteria import GaiaXCriterion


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

