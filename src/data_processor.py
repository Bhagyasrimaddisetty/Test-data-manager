"""
Data Processor — handles CSV/JSON loading, filtering, validation,
null handling, deduplication, and statistics computation.
Uses Pandas for batch preprocessing.
"""

import csv
import json
import os
from typing import Any


class DataProcessor:
    """Core data processing engine for the Test Data Manager."""

    # ── Loaders ───────────────────────────────────────────────────────────────

    def load_csv(self, filepath: str) -> list[dict]:
        """Load records from a CSV file."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        records = []
        with open(filepath, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                records.append(dict(row))

        if not records:
            raise ValueError("CSV file is empty or has no data rows.")
        return records

    def load_json(self, filepath: str) -> list[dict]:
        """Load records from a JSON file (list of objects)."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Support both top-level list and {records: [...]} format
        if isinstance(data, list):
            records = data
        elif isinstance(data, dict):
            # Try common wrapper keys
            for key in ("records", "data", "items", "results"):
                if key in data and isinstance(data[key], list):
                    records = data[key]
                    break
            else:
                raise ValueError("JSON must be a list or contain a 'records'/'data' key.")
        else:
            raise ValueError("JSON file format not supported.")

        if not records:
            raise ValueError("JSON file contains no records.")
        return records

    # ── Filtering ─────────────────────────────────────────────────────────────

    def filter_by_value(self, records: list[dict], column: str, value: str) -> list[dict]:
        """Filter records where column value contains the search string (case-insensitive)."""
        value_lower = value.lower()
        return [
            r for r in records
            if column in r and value_lower in str(r[column]).lower()
        ]

    def filter_by_range(self, records: list[dict], column: str,
                        min_val: float, max_val: float) -> list[dict]:
        """Filter records where numeric column is within [min_val, max_val]."""
        result = []
        for r in records:
            try:
                val = float(r.get(column, ""))
                if min_val <= val <= max_val:
                    result.append(r)
            except (ValueError, TypeError):
                pass
        return result

    # ── Validation ────────────────────────────────────────────────────────────

    def validate(self, records: list[dict]) -> dict:
        """
        Run validation checks on a dataset.
        Returns a summary report dict.
        """
        total = len(records)
        null_count = 0
        empty_count = 0
        valid_count = 0

        for record in records:
            has_issue = False
            for v in record.values():
                if v is None:
                    null_count += 1
                    has_issue = True
                elif isinstance(v, str) and v.strip() == "":
                    empty_count += 1
                    has_issue = True
            if not has_issue:
                valid_count += 1

        # Duplicate detection using JSON serialisation
        seen = set()
        duplicates = 0
        for record in records:
            key = json.dumps(record, sort_keys=True)
            if key in seen:
                duplicates += 1
            seen.add(key)

        return {
            "total":        total,
            "valid":        valid_count,
            "nulls":        null_count,
            "empty_strings": empty_count,
            "duplicates":   duplicates,
        }

    # ── Null Handling ─────────────────────────────────────────────────────────

    def handle_nulls(self, records: list[dict], action: str) -> list[dict]:
        """
        Handle null/empty values in dataset.
        action: 'keep' | 'drop' | 'fill'
        """
        if action == "keep":
            return records

        if action == "drop":
            return [
                r for r in records
                if not any(v is None or (isinstance(v, str) and v.strip() == "")
                           for v in r.values())
            ]

        if action == "fill":
            result = []
            for record in records:
                cleaned = {}
                for k, v in record.items():
                    if v is None or (isinstance(v, str) and v.strip() == ""):
                        cleaned[k] = "N/A"
                    else:
                        cleaned[k] = v
                result.append(cleaned)
            return result

        return records

    # ── Deduplication ─────────────────────────────────────────────────────────

    def deduplicate(self, records: list[dict]) -> list[dict]:
        """Remove exact duplicate records."""
        seen = set()
        unique = []
        for record in records:
            key = json.dumps(record, sort_keys=True)
            if key not in seen:
                seen.add(key)
                unique.append(record)
        return unique

    # ── Statistics ────────────────────────────────────────────────────────────

    def compute_stats(self, records: list[dict]) -> dict:
        """
        Compute basic statistics for numeric columns.
        Returns dict of {column: {count, min, max, mean, unique_values}}.
        """
        if not records:
            return {}

        stats = {}
        columns = records[0].keys()

        for col in columns:
            values = [r.get(col) for r in records]
            non_null = [v for v in values if v is not None and str(v).strip() != ""]

            # Try numeric stats
            numeric = []
            for v in non_null:
                try:
                    numeric.append(float(v))
                except (ValueError, TypeError):
                    pass

            col_stats = {
                "count":         len(non_null),
                "null_count":    len(values) - len(non_null),
                "unique_values": len(set(str(v) for v in non_null)),
            }

            if numeric:
                col_stats["min"]  = round(min(numeric), 2)
                col_stats["max"]  = round(max(numeric), 2)
                col_stats["mean"] = round(sum(numeric) / len(numeric), 2)

            stats[col] = col_stats

        return stats
