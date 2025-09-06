from flask import Flask, render_template, request
from fractions import Fraction
import re

app = Flask(__name__)


# --- Parsing Function ---
def parse_length(s):
    s = s.strip().lower().replace("’", "'").replace("”", '"').replace("″", '"').replace("–", "-")
    feet = 0
    inches = 0

    # Match patterns like 12-5 1/2, 12' 5 1/2", 5.5", 12.5'
    feet_match = re.search(r"(\d+(\.\d+)?)\s*(?:'|ft|feet)?", s)
    inch_match = re.search(r"(\d+(\s+\d+/\d+|\.\d+)?)\s*(?:\"|in|inch)?", s)

    if feet_match:
        feet = float(Fraction(feet_match.group(1)))
    if inch_match:
        inches = float(Fraction(inch_match.group(1)))

    total_inches = feet * 12 + inches
    return total_inches  # Always store internally as inches


# --- Conversion Functions ---
def to_decimal_feet(inches):
    return inches / 12


def to_decimal_inches(inches):
    return inches


def to_feet_inches(inches, denom=None):
    feet = int(inches // 12)
    inch_rem = inches - feet * 12
    if denom:
        frac = Fraction(inch_rem).limit_denominator(denom)
        return f"{feet}' {frac.numerator}/{frac.denominator}\"" if frac.numerator else f"{feet}'"
    else:
        return f"{feet}' {inch_rem:.4f}\""


# --- Routes ---
@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    mode = request.form.get("mode", "add")
    output_format = request.form.get("output_format", "feet_inches")

    if request.method == "POST":
        try:
            if mode == "add":
                inputs = request.form.get("inputs", "").split(",")
                total_inches = sum(parse_length(i) for i in inputs if i.strip())
                result = format_output(total_inches, output_format)

            elif mode == "divide":
                length_str = request.form.get("length", "")
                spaces = int(request.form.get("spaces", "1"))
                total_inches = parse_length(length_str)
                each_space = total_inches / spaces
                result = format_output(each_space, output_format)

        except Exception as e:
            result = f"Error: {e}"

    return render_template("index.html", result=result)


def format_output(inches, fmt):
    if fmt == "feet_inches":
        return to_feet_inches(inches)
    elif fmt == "feet_inches_16":
        return to_feet_inches(inches, 16)
    elif fmt == "feet_inches_32":
        return to_feet_inches(inches, 32)
    elif fmt == "feet_inches_64":
        return to_feet_inches(inches, 64)
    elif fmt == "decimal_feet":
        return f"{to_decimal_feet(inches):.4f} ft"
    elif fmt == "decimal_inches":
        return f"{to_decimal_inches(inches):.4f} in"
    else:
        return str(inches)


if __name__ == "__main__":
    app.run(debug=True)