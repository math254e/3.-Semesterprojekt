from dataclasses import dataclass


@dataclass(frozen=True)
class ComparisonResult:
    wrong: int
    missing: int
    extra: int
    sent_count: int

    @property
    def errors(self) -> int:
        return self.wrong + self.missing + self.extra

    @property
    def error_rate(self) -> float:
        return 100 * self.errors / self.sent_count


def compare_details(expected: str, received: str) -> ComparisonResult:
    if not expected:
        raise ValueError("Send at least one character to calculate an error rate.")

    # Compare by total edits first, then prefer fewer substitutions on ties.
    previous_row = [(prefix_length, 0) for prefix_length in range(len(received) + 1)]

    for sent_index, sent_character in enumerate(expected, start=1):
        current_row = [(sent_index, 0)]

        for received_index, received_character in enumerate(received, start=1):
            errors, wrong = previous_row[received_index]
            delete = (errors + 1, wrong)
            errors, wrong = current_row[-1]
            insert = (errors + 1, wrong)
            errors, wrong = previous_row[received_index - 1]
            different = int(sent_character != received_character)
            match_or_replace = (errors + different, wrong + different)
            current_row.append(min(delete, insert, match_or_replace))

        previous_row = current_row

    errors, wrong = previous_row[-1]
    gap_errors = errors - wrong
    # Missing + extra is the gap count, and missing - extra is the length difference.
    missing = (gap_errors + len(expected) - len(received)) // 2
    extra = gap_errors - missing
    return ComparisonResult(wrong, missing, extra, len(expected))


def compare(input: str, output: str) -> tuple[int, float]:
    result = compare_details(input, output)
    return result.errors, result.error_rate
