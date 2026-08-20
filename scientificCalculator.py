#!/usr/bin/env python3
"""
Smart Scientific Calculator
============================
A menu-driven calculator supporting arithmetic and scientific operations,
with input validation and persistent history (saved to a JSON file).

Run:
    python3 smart_calculator.py
"""

import json
import math
import os
from datetime import datetime

HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calc_history.json")


# ----------------------------------------------------------------------
# Persistence
# ----------------------------------------------------------------------
class HistoryManager:
    """Handles loading, saving, and displaying calculation history."""

    def __init__(self, filepath: str = HISTORY_FILE):
        self.filepath = filepath
        self.history = self._load()

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                print("⚠️  History file was corrupted. Starting with empty history.")
                return []
        return []

    def _save(self):
        try:
            with open(self.filepath, "w") as f:
                json.dump(self.history, f, indent=2)
        except IOError as e:
            print(f"⚠️  Could not save history: {e}")

    def add_entry(self, operation: str, operands: list, result):
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operation": operation,
            "operands": operands,
            "result": result,
        }
        self.history.append(entry)
        self._save()

    def show(self, limit: int = None):
        if not self.history:
            print("\n(No history yet)")
            return
        entries = self.history[-limit:] if limit else self.history
        print("\n----- Calculation History -----")
        for i, e in enumerate(entries, 1):
            operands_str = ", ".join(str(o) for o in e["operands"])
            print(f"{i:>3}. [{e['timestamp']}] {e['operation']}({operands_str}) = {e['result']}")
        print("--------------------------------")

    def clear(self):
        self.history = []
        self._save()
        print("✅ History cleared.")


# ----------------------------------------------------------------------
# Validation helpers
# ----------------------------------------------------------------------
def get_number(prompt: str) -> float:
    """Prompt repeatedly until a valid float is entered."""
    while True:
        raw = input(prompt).strip()
        try:
            return float(raw)
        except ValueError:
            print("❌ Invalid number. Please enter a numeric value (e.g. 3, -2.5, 1e3).")


def get_menu_choice(prompt: str, valid_choices: set) -> str:
    """Prompt repeatedly until a valid menu choice is entered."""
    while True:
        choice = input(prompt).strip()
        if choice in valid_choices:
            return choice
        print(f"❌ Invalid choice. Please select one of: {', '.join(sorted(valid_choices))}")


# ----------------------------------------------------------------------
# Operations
# ----------------------------------------------------------------------
class CalculatorError(Exception):
    """Custom error for calculator-specific issues (e.g. divide by zero)."""


def op_add(a, b):
    return a + b


def op_subtract(a, b):
    return a - b


def op_multiply(a, b):
    return a * b


def op_divide(a, b):
    if b == 0:
        raise CalculatorError("Division by zero is undefined.")
    return a / b


def op_power(a, b):
    return a ** b


def op_modulus(a, b):
    if b == 0:
        raise CalculatorError("Modulus by zero is undefined.")
    return a % b


def op_sqrt(a):
    if a < 0:
        raise CalculatorError("Cannot take square root of a negative number.")
    return math.sqrt(a)


def op_sin(a):
    return math.sin(math.radians(a))


def op_cos(a):
    return math.cos(math.radians(a))


def op_tan(a):
    return math.tan(math.radians(a))


def op_log(a):
    if a <= 0:
        raise CalculatorError("Logarithm undefined for values <= 0.")
    return math.log10(a)


def op_ln(a):
    if a <= 0:
        raise CalculatorError("Natural log undefined for values <= 0.")
    return math.log(a)


def op_factorial(a):
    if a < 0 or a != int(a):
        raise CalculatorError("Factorial requires a non-negative integer.")
    return math.factorial(int(a))


# Menu definitions: code -> (label, function, number_of_operands)
BINARY_OPS = {
    "1": ("Addition (+)", op_add),
    "2": ("Subtraction (-)", op_subtract),
    "3": ("Multiplication (*)", op_multiply),
    "4": ("Division (/)", op_divide),
    "5": ("Power (^)", op_power),
    "6": ("Modulus (%)", op_modulus),
}

UNARY_OPS = {
    "7": ("Square Root (√)", op_sqrt),
    "8": ("Sine (sin, degrees)", op_sin),
    "9": ("Cosine (cos, degrees)", op_cos),
    "10": ("Tangent (tan, degrees)", op_tan),
    "11": ("Logarithm base 10 (log)", op_log),
    "12": ("Natural Log (ln)", op_ln),
    "13": ("Factorial (n!)", op_factorial),
}


# ----------------------------------------------------------------------
# Menu / UI
# ----------------------------------------------------------------------
def print_main_menu():
    print("\n===== SMART SCIENTIFIC CALCULATOR =====")
    print("-- Arithmetic --")
    for code, (label, _) in BINARY_OPS.items():
        print(f"  {code}. {label}")
    print("-- Scientific --")
    for code, (label, _) in UNARY_OPS.items():
        print(f"  {code}. {label}")
    print("-- Other --")
    print("  H. Show History")
    print("  C. Clear History")
    print("  Q. Quit")
    print("=========================================")


def run():
    history = HistoryManager()
    valid_choices = set(BINARY_OPS.keys()) | set(UNARY_OPS.keys()) | {"H", "C", "Q"}

    print("Welcome to the Smart Scientific Calculator!")
    print(f"History is saved to: {history.filepath}")

    while True:
        print_main_menu()
        choice = get_menu_choice("Select an option: ", valid_choices).upper()
        # Normalize back since dict keys for ops are lowercase digits/strings
        raw_choice = choice if choice in {"H", "C", "Q"} else choice

        if choice == "Q":
            print("Goodbye! 👋")
            break

        if choice == "H":
            history.show()
            continue

        if choice == "C":
            confirm = input("Are you sure you want to clear history? (y/n): ").strip().lower()
            if confirm == "y":
                history.clear()
            continue

        # Binary operations
        if choice in BINARY_OPS:
            label, func = BINARY_OPS[choice]
            a = get_number("Enter first operand: ")
            b = get_number("Enter second operand: ")
            try:
                result = func(a, b)
                print(f"✅ Result: {result}")
                history.add_entry(label, [a, b], result)
            except CalculatorError as e:
                print(f"❌ Error: {e}")
            continue

        # Unary operations
        if choice in UNARY_OPS:
            label, func = UNARY_OPS[choice]
            a = get_number("Enter operand: ")
            try:
                result = func(a)
                print(f"✅ Result: {result}")
                history.add_entry(label, [a], result)
            except CalculatorError as e:
                print(f"❌ Error: {e}")
            continue


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n\nInterrupted. Goodbye! 👋")