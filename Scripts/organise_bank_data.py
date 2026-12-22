# %% Water stress project/ Read me
#
# organise_bank_data.py  (version 2, 22/12/2026)
# ING Business Banking data for the water-stress internship:
# Q3 link clients to sectors, Q4 prioritise exposures, Q5 support solutions.
#
# Run this file ON THE PC WHERE THE BANK DATA ARE.
# Spyder: run the cells one by one (Ctrl+Enter), or the whole file (F5).
# The code never prints client IDs, client names or amounts.
#
# Folders inside your project folder (Step 1 makes them):
#   01_raw      put the original Excel file here. The code only reads it.
#   02_working  clean data, code key and totals. Client level: NEVER share these files.
#   03_results  profile and summary tables. Percentages only: check them, then you may share.
#
# Step 1 Read the data | Step 2 Tidy and check | Step 3 Client codes
# Step 4 Summary tables | Step 5 Save the results


# %% Water stress project/ Step 1 - Read the data

import os
import re
import warnings
import pandas as pd


def read_bank_data(project_folder, file_name, sheet, header_row):

    lines = []                         # Profile text (safe to share)
    def say(text=""):                  # Print a line AND keep it for the profile
        print(text)
        lines.append(str(text))

    warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

# Guide users when the project folder or the file is not found
    if not os.path.isdir(project_folder):
        raise FileNotFoundError(f"Project folder not found: {project_folder}. "
                                "Please add the path of your project folder in the call below.")
    for folder in ("01_raw", "02_working", "03_results"):              # Make the folders if needed
        os.makedirs(os.path.join(project_folder, folder), exist_ok=True)
    file_path = os.path.join(project_folder, "01_raw", file_name)
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"{file_name} is not in {os.path.join(project_folder, '01_raw')}. "
                                "Please put the original Excel file there, or correct file_name.")

# Load the dataset NOTE: the code only reads the original file
    raw = pd.read_excel(file_path, sheet_name=sheet, header=header_row - 1)
    say("STEP 1 - Read the data")
    say(f"File: {file_name}   sheet: {sheet}   header row: {header_row}")


# Create a dictionary of the standard column names and the names they may have in the file
# (names are compared after tidying: lower case, spaces and "-" become "_")
    column_info = {
        "segment":             ["bb_scope_level_2"],               # BB_Scope_level_2
        "portfolio":           ["portfolio"],                      # Portfolio
        "customer_id":         ["customer_id"],                    # CUSTOMER_ID       (sensitive)
        "customer_name":       ["customer_descr"],                 # CUSTOMER-DESCR    (sensitive)
        "maturity_date":       ["maturity_date"],                  # MATURITY_date
        "metric":              ["sum_of_metric"],                  # sum_of metric
        "econ_sector_1":       ["econ_sector_1_descr"],            # ECON_Sector _1_descr
        "water_stress_score":  ["watre_stress", "water_stress"],   # watre_stress
        "water_stress_rating": ["water_stress_rating"],            # water _stress_rating
        "ead_eur":             ["sum_of_ead_e"],                   # Sum_of EAD_E
        "os_e":                ["sum_of_os_e"],                    # Sum_of OS_E
        "os_r":                ["sum_of_os_r"],                    # Sum_of OS_r
        "gca":                 ["sum_of_gca"],                     # Sum_of GCA
        }

# A- Tidy the column names of the file (e.g. "ECON_Sector _1_descr " -> "econ_sector_1_descr")
    tidy_names = []
    for col in raw.columns:
        name = re.sub(r"[\s\-]+", "_", str(col).strip().lower())   # Spaces and "-" become "_"
        tidy_names.append(re.sub(r"_+", "_", name).strip("_"))     # "__" becomes "_"

# B- Match each column of the file with a standard name
    found = {}                                                     # Standard name -> name in the file
    unknown = []                                                   # Columns that are not used
    for col, name in zip(raw.columns, tidy_names):
        match = [std for std, names in column_info.items() if name in names]
        if match and match[0] not in found:
            found[match[0]] = col
        else:
            unknown.append(str(col).strip())

    say(f"Columns recognised: {len(found)} of {len(column_info)}")
    for std, col in found.items():
        say(f"  {str(col).strip():<24} -> {std}")
    missing = [std for std in column_info if std not in found]
    if missing:
        say("  Not found: " + ", ".join(missing))
    if unknown:
        say("  Not used (unknown names): " + ", ".join(unknown))

# C- Guide users when a needed column is missing (client ID and EAD)
    for needed in ("customer_id", "ead_eur"):
        if needed not in found:
            raise ValueError(f"No column found for '{needed}'. Please check header_row "
                             "and the column names printed above.")

# D- Keep the recognised columns with their standard names
    data = raw[list(found.values())].copy()
    data.columns = list(found.keys())
    return data, lines

# raw_data, profile_01 = read_bank_data(r"C:\...\Water_stress_data", "BB_portfolio.xlsx", 0, 1)
# %% Water stress project/ Step 1 - Read the data "Call The Function"

#  Please add the path of your project folder (the folder that holds 01_raw)  <<<<----------------
project_folder = r"C:\Users\YOUR_NAME\Desktop\Water_stress_data"

#  Please add the name of the original Excel file in 01_raw  <<<<----------------
file_name = "BB_portfolio.xlsx"

sheet = 0          # 0 = first sheet, or the sheet name in quotes, e.g. "Data"
header_row = 1     # Excel row number that holds the column names

raw_data, profile_01 = read_bank_data(project_folder, file_name, sheet, header_row)


# %% Water stress project/ Step 2 - Tidy and check the data

import re
import numbers
import warnings
from datetime import date, datetime, timedelta
import numpy as np
import pandas as pd


def tidy_and_check(raw_data, drop_exact_duplicates):

    lines = []                         # Profile text (safe to share)
    def say(text=""):                  # Print a line AND keep it for the profile
        print(text)
        lines.append(str(text))

    def pct(share):                    # 0.1234 -> "12.3%"
        return "-" if pd.isna(share) else f"{share * 100:.1f}%"

    warnings.simplefilter("ignore", FutureWarning)
    data = raw_data.copy()
    categories = ["segment", "portfolio", "econ_sector_1", "water_stress_rating"]   # Groups (text)
    amounts = ["ead_eur", "os_e", "os_r", "gca", "metric"]       # Only % zero / negative / missing are shown
    say()
    say("STEP 2 - Tidy and check the data (no IDs, names or amounts are shown)")


#-------------------------------------------------------------------<<< Small tools used in this step >>>

# Text without extra spaces; empty or "(blank)" -> missing; 12.0 -> "12" (e.g. client IDs)
    def clean_text(value):
        if pd.isna(value):
            return None
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        text = str(value).strip()
        return None if not text or text.lower() in ("(blank)", "(leeg)", "(vide)") else text

# A number written as text: "1.234,56" / "1,234.56" / "1234,56" -> 1234.56
    def text_to_number(text):
        s = re.sub(r"[\s\u20ac]", "", str(text))         # Drop spaces and the euro sign
        if "," in s and "." in s:                         # The last sign is the decimal sign
            if s.rfind(",") > s.rfind("."):
                s = s.replace(".", "").replace(",", ".")
            else:
                s = s.replace(",", "")
        elif "," in s:                                    # Belgian decimal comma
            s = s.replace(",", ".")
        try:
            return float(s)
        except ValueError:
            return np.nan

# Numbers stored as numbers OR as text. Returns the numbers, the share stored as text
# and the share that could not be read
    def to_number(series):
        number = series.map(lambda v: float(v) if isinstance(v, numbers.Real)
                            and not isinstance(v, bool) else np.nan).astype(float)
        as_text = number.isna() & series.notna()
        if as_text.any():
            number.loc[as_text] = series[as_text].map(text_to_number).astype(float)
        unread = number.isna() & series.notna()
        return number, as_text.mean(), unread.mean()

# (date, year) from a date, an Excel day number OR a text such as 31/12/2035
# Years after 2200 (e.g. 9999 = no end date) keep only the year
    def read_date(value):
        if pd.isna(value):
            return pd.NaT, None
        if isinstance(value, (datetime, date)):                     # Also pandas Timestamps
            stamp = value
        elif isinstance(value, numbers.Real) and not isinstance(value, bool):
            number = float(value)
            if 1900 <= number <= 2200 and number.is_integer():
                return pd.NaT, int(number)                            # Only a year was given
            if not 20000 <= number <= 2958465:                        # Not an Excel day number
                return pd.NaT, None
            stamp = datetime(1899, 12, 30) + timedelta(days=number)
        else:
            text = str(value).strip()
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    stamp = pd.to_datetime(text, dayfirst=True)
            except (ValueError, TypeError, OverflowError):
                found = re.search(r"(?<!\d)(\d{4})(?!\d)", text)      # e.g. 31/12/9999
                year = int(found.group(1)) if found else None
                return pd.NaT, (year if year and 1900 <= year <= 9999 else None)
            if pd.isna(stamp):
                return pd.NaT, None
        year = stamp.year
        return (pd.Timestamp(stamp) if year <= 2200 else pd.NaT), year

# Group the maturity years (until 2030, 2031-2040, after 2040)
    def maturity_bucket(year):
        if pd.isna(year):
            return "(no date)"
        if year > 2100:
            return "open-ended (year after 2100)"
        if year <= 2030:
            return "until 2030"
        return "2031-2040" if year <= 2040 else "after 2040"


#-------------------------------------------------------------------<<< Tidy the data >>>

# A- Turn empty texts into missing values AND tidy the text columns
    for col in data.columns:
        if not (pd.api.types.is_numeric_dtype(data[col])
                or pd.api.types.is_datetime64_any_dtype(data[col])):
            data[col] = data[col].map(lambda v: np.nan if isinstance(v, str) and not v.strip() else v)
    for col in ["customer_id", "customer_name"] + categories:
        if col in data:
            data[col] = data[col].map(clean_text)

# B- Remove empty rows
    before = len(data)
    data = data.dropna(how="all")
    say(f"Empty rows removed: {before - len(data)}")

# C- Remove the total rows of a PivotTable (Grand Total, Subtotal, Eindtotaal, Total general)
#    They would count the EAD twice
    is_total = pd.Series(False, index=data.index)
    for col in ("segment", "portfolio", "customer_id", "econ_sector_1"):
        if col in data:
            is_total |= data[col].astype(str).str.contains(r"\b(?:sub)?total\b|totaal",
                                                           case=False, regex=True)
    data = data[~is_total].copy()
    say(f"Total/subtotal rows removed: {int(is_total.sum())}")

# D- Read the amounts and the water-stress score as numbers
    notes = {}
    for col in amounts + ["water_stress_score"]:
        if col in data:
            data[col], as_text, unread = to_number(data[col])
            notes[col] = f"stored as text {pct(as_text)}, unreadable {pct(unread)}"

# E- Read the maturity dates AND keep the year
    if "maturity_date" in data:
        if pd.api.types.is_datetime64_any_dtype(data["maturity_date"]):
            data["maturity_year"] = data["maturity_date"].dt.year.astype("Int64")
        else:
            pairs = data["maturity_date"].map(read_date)
            data["maturity_date"] = pd.to_datetime(pairs.map(lambda p: p[0]), errors="coerce")
            data["maturity_year"] = pd.array(pairs.map(lambda p: p[1]).tolist(), dtype="Int64")

# F- Exact duplicates: kept, unless drop_exact_duplicates = True
    duplicates = data.duplicated()
    say(f"Rows that are exact copies of another row: {pct(duplicates.mean())}"
        + (" (removed)" if drop_exact_duplicates
           else " (kept; set drop_exact_duplicates = True to remove them)"))
    if drop_exact_duplicates:
        data = data[~duplicates].copy()

# G- Group the maturity years
    if "maturity_year" in data:
        data["maturity_bucket"] = data["maturity_year"].map(maturity_bucket)


#-------------------------------------------------------------------<<< Check the data (percentages only) >>>

# A- One line per column: missing values AND notes (no IDs, names or amounts)
    say()
    say(f"{'Column':<22}{'Missing':>8}   Notes")
    this_year = date.today().year
    standard_columns = ["segment", "portfolio", "customer_id", "customer_name", "maturity_date",
                        "metric", "econ_sector_1", "water_stress_score", "water_stress_rating",
                        "ead_eur", "os_e", "os_r", "gca"]
    for col in [c for c in standard_columns if c in data]:
        values = data[col]
        missing = values.isna().mean()
        if col == "customer_id":
            per_client = values.value_counts()
            note = (f"values hidden; rows per client: average {per_client.mean():.2f}, "
                    f"maximum {per_client.max()}")
        elif col == "customer_name":
            note = "values hidden"
        elif col in amounts:
            note = (f"zero {pct((values == 0).mean())}, negative {pct((values < 0).mean())}, "
                    f"{notes[col]}")
            if col == "metric":
                filled = values.dropna()
                note += (f", whole numbers {pct((filled % 1 == 0).mean())}, "
                         f"different values: {filled.nunique()}")
        elif col == "water_stress_score":
            filled = values.dropna()
            note = (f"min {filled.min():.2f}, median {filled.median():.2f}, "
                    f"max {filled.max():.2f}, whole numbers {pct((filled % 1 == 0).mean())}, "
                    f"different values: {filled.nunique()}; {notes[col]}")
        elif col == "maturity_date":
            years = data["maturity_year"].dropna()
            missing = data["maturity_year"].isna().mean()            # Year 9999 is not missing
            note = (f"years {years.min()} to {years.max()}; before {this_year}: "
                    f"{pct((years < this_year).mean())}; after 2100: {pct((years > 2100).mean())}")
        else:
            note = f"different values: {values.nunique()} (see below)"
        say(f"{col:<22}{pct(missing):>8}   {note}")

# B- Rows without a client ID (often a PivotTable layout)
    no_id = data["customer_id"].isna().mean()
    if no_id > 0:
        say()
        say(f"WARNING: {pct(no_id)} of the rows have no client ID. If the file comes from a "
            "PivotTable, choose PivotTable Design > Report Layout > Repeat All Item Labels, "
            "and export again.")

# C- Clients with more than one value (shows if a column is per client or per loan)
    say()
    say("Clients with more than one value (shows if a column is per client or per loan):")
    groups = data.dropna(subset=["customer_id"]).groupby("customer_id")
    for col in ["segment", "portfolio", "econ_sector_1", "water_stress_score",
                "water_stress_rating", "maturity_date"]:
        if col in data:
            say(f"  {col:<22}{pct(groups[col].nunique().gt(1).mean()):>8}")

# D- Values of the category columns (% of rows); for the rating also the score range
    say()
    say("Values of the category columns (% of rows):")
    for col in [c for c in categories if c in data]:
        say(f"  {col}:")
        labels = data[col].fillna("(missing)")
        score_range = None
        if col == "water_stress_rating" and "water_stress_score" in data:
            score_range = data.groupby(labels)["water_stress_score"].agg(["min", "max"])
        for label, share in labels.value_counts(normalize=True).items():
            extra = ""
            if score_range is not None and label in score_range.index:
                low, high = score_range.loc[label]
                extra = f"   score {low:.2f} to {high:.2f}"
            say(f"    {label:<45}{pct(share):>8}{extra}")

    return data, lines

# data, profile_02 = tidy_and_check(raw_data, False)
# %% Water stress project/ Step 2 - Tidy and check the data "Call The Function"

drop_exact_duplicates = False     # True = remove rows that are exact copies of another row

data, profile_02 = tidy_and_check(raw_data, drop_exact_duplicates)


# %% Water stress project/ Step 3 - Client codes

import os
from datetime import date
import pandas as pd


def make_client_codes(data, project_folder, file_name):

    lines = []                         # Profile text (safe to share)
    def say(text=""):                  # Print a line AND keep it for the profile
        print(text)
        lines.append(str(text))

    data = data.copy()
    working = os.path.join(project_folder, "02_working")
    key_file = os.path.join(working, "customer_key.xlsx")
    say()
    say("STEP 3 - Clean working table with client codes (stays on this PC)")

# A- Load the code key if it exists (the same clients keep the same codes)
    codes = {}                                        # Client ID -> client code
    old_names = {}                                    # Client ID -> client name (old key)
    if os.path.exists(key_file):
        old = pd.read_excel(key_file, dtype=str)
        codes = dict(zip(old["customer_id"], old["client_code"]))
        if "customer_name" in old:
            old_names = dict(zip(old["customer_id"], old["customer_name"]))
        say("Existing code key found: known clients keep their codes.")

# B- Give a code to each new client (C000001, C000002, ...)
    used = [int(c[1:]) for c in codes.values() if isinstance(c, str) and c[1:].isdigit()]
    number = max(used, default=0)
    for customer in data["customer_id"].dropna().unique():
        if customer not in codes:
            number += 1
            codes[customer] = f"C{number:06d}"
    data.insert(0, "client_code", data["customer_id"].map(codes))

# C- Save the code key (code, ID, name) NOTE: keep it safe, never share it  <<<<----------------
    key = pd.DataFrame({"client_code": list(codes.values()), "customer_id": list(codes.keys())})
    if "customer_name" in data:
        names = data.dropna(subset=["customer_id"]).groupby("customer_id")["customer_name"].first()
        key["customer_name"] = key["customer_id"].map(names).fillna(key["customer_id"].map(old_names))
    key.sort_values("client_code").to_excel(key_file, index=False)

# D- Remove the IDs and names AND save the clean data
    clean_data = data.drop(columns=[c for c in ("customer_id", "customer_name") if c in data])
    say("Saving the clean table (this can take a minute for a large file) ...")
    if len(clean_data) < 1_000_000:
        clean_file = os.path.join(working, "clean_data.xlsx")
        clean_data.to_excel(clean_file, index=False)
    else:                                                       # Too many rows for Excel
        clean_file = os.path.join(working, "clean_data.csv")
        clean_data.to_csv(clean_file, index=False, sep=";", decimal=",", encoding="utf-8-sig")

# E- Save the totals (counts and amounts) for you only
    totals = [f"Made on {date.today()} from {file_name}. FOR YOU ONLY - do not share.",
              f"Rows: {len(data)}",
              f"Clients: {data['client_code'].nunique()}"]
    for col in ("ead_eur", "os_e", "os_r", "gca", "metric"):
        if col in data:
            totals.append(f"Total {col}: {data[col].sum():,.2f}")
    with open(os.path.join(working, "local_totals.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(totals) + "\n")

    say(f"Clean data: 02_working/{os.path.basename(clean_file)}  (client codes; no IDs or names)")
    say("Code key:   02_working/customer_key.xlsx  (code, ID, name: keep it safe, never share)")
    say("Totals:     02_working/local_totals.txt  (counts and amounts: for you only)")
    say(f"Rows with a client code: {data['client_code'].notna().mean() * 100:.1f}%")
    return clean_data, lines

# clean_data, profile_03 = make_client_codes(data, project_folder, file_name)
# %% Water stress project/ Step 3 - Client codes "Call The Function"

clean_data, profile_03 = make_client_codes(data, project_folder, file_name)


# %% Water stress project/ Step 4 - Summary tables

import numpy as np
import pandas as pd


def summary_tables(clean_data, table_choice, small_group):

    lines = []                         # Profile text (safe to share)
    def say(text=""):                  # Print a line AND keep it for the profile
        print(text)
        lines.append(str(text))

    s = clean_data.copy()
    say()
    say("STEP 4 - Summary tables (% of total EAD and % of clients)")

# Create a dictionary of the tables and the column(s) used to group the EAD
    table_info = {
        "By_sector":             "econ_sector_1",                            # ING sector (ECON 1)
        "By_water_stress":       "water_stress_rating",                      # Water-stress rating
        "Sector_x_water_stress": ("econ_sector_1", "water_stress_rating"),   # Both together
        "By_maturity":           "maturity_bucket",                          # Until 2030, 2031-2040, ...
        "By_segment":            "segment",                                  # BB_Scope_level_2
        "By_portfolio":          "portfolio",                                # Portfolio
        }

# Which tables to compute (providing an option to compute all tables at once)
    if str(table_choice).strip().lower() in ("", "all"):
        names = list(table_info.keys())
    else:
        names = [n for n in table_info if n.lower() == str(table_choice).strip().lower()]
# Guide users to choose a predefined table
        if not names:
            raise ValueError(f"Table '{table_choice}' is not in the list. Please choose one of "
                             f"({', '.join(table_info)}) OR all tables at once (all)")


# A- Totals used for the percentages
    for col in ("segment", "portfolio", "econ_sector_1", "water_stress_rating"):
        if col in s:
            s[col] = s[col].fillna("(missing)")
    total_ead = s["ead_eur"].sum()
    total_clients = s["client_code"].nunique()
    if not total_ead > 0 or total_clients == 0:
        say("No positive EAD or no clients found: no tables made.")
        return {}, lines

# B- EAD-weighted water-stress score (average score, weighted by EAD)
    has_score = "water_stress_score" in s
    if has_score:
        both = s["water_stress_score"].notna() & s["ead_eur"].notna()
        s["_weight"] = s["ead_eur"].where(both, 0.0)
        s["_score_x_weight"] = (s["water_stress_score"] * s["ead_eur"]).where(both, 0.0)
        weight = s["_weight"].sum()
        say(f"EAD-weighted water-stress score of the whole portfolio: "
            f"{s['_score_x_weight'].sum() / weight if weight else float('nan'):.2f}")

# C- Order of the rows: ratings from the lowest to the highest score, maturity in time order
    rating_order = []
    if "water_stress_rating" in s:
        if has_score:
            mean_score = s.groupby("water_stress_rating")["water_stress_score"].mean().sort_values()
            rating_order = [r for r in mean_score.index if r != "(missing)"]
            rating_order += ["(missing)"] if "(missing)" in mean_score.index else []
        else:
            rating_order = sorted(s["water_stress_rating"].unique())
    row_order = {"water_stress_rating": rating_order,
                 "maturity_bucket": ["until 2030", "2031-2040", "after 2040",
                                     "open-ended (year after 2100)", "(no date)"]}

# D- Compute the tables
    small_flag = f"fewer than {small_group} clients"
    tables = {}
    for name in names:
        by = table_info[name]
        needed = by if isinstance(by, tuple) else (by,)
        if any(col not in s for col in needed):
            say(f"[{name}] skipped: column not in the data")
            continue

        if isinstance(by, tuple):                       # Cross table: % of total EAD
            cross = s.pivot_table(index=by[0], columns=by[1], values="ead_eur",
                                  aggfunc="sum", fill_value=0) / total_ead * 100
            cross = cross[[r for r in rating_order if r in cross.columns]]
            cross["Total"] = cross.sum(axis=1)
            tables[name] = cross.sort_values("Total", ascending=False).round(2)
        else:
            groups = s.groupby(by)
            clients = groups["client_code"].nunique()
            table = pd.DataFrame({"% of EAD": groups["ead_eur"].sum() / total_ead * 100,
                                  "% of clients": clients / total_clients * 100})
            if has_score:
                weights = groups["_weight"].sum()
                table["EAD-weighted water-stress score"] = (groups["_score_x_weight"].sum()
                                                            / weights.where(weights != 0))
            table[small_flag] = np.where(clients < small_group, "yes", "")
            if by in row_order:
                table = table.reindex([r for r in row_order[by] if r in table.index])
            else:
                table = table.sort_values("% of EAD", ascending=False)
            tables[name] = table.round(2)

        say()
        say(f"[{name}]" + ("  (% of total EAD)" if isinstance(by, tuple) else ""))
        say(tables[name].round(1).to_string())

    return tables, lines

# summary, profile_04 = summary_tables(clean_data, "all", 5)
# %% Water stress project/ Step 4 - Summary tables "Call The Function"

table_choice = input("Please choose a table (By_sector, By_water_stress, Sector_x_water_stress, "
                     "By_maturity, By_segment, By_portfolio) OR all tables at once (all or Enter)..")
small_group = 5    # Rows with fewer clients than this are flagged (careful before you publish them)

summary, profile_04 = summary_tables(clean_data, table_choice, small_group)


# %% Water stress project/ Step 5 - Save the results

import os
from datetime import date
import pandas as pd


def save_results(summary, profile, project_folder, file_name, small_group):

    results = os.path.join(project_folder, "03_results")

# A- Save the profile text (the same text as printed above)
    profile = [f"organise_bank_data.py - run on {date.today()}",
               "This text has no client IDs, names or amounts. Check it before you share it.",
               ""] + profile
    with open(os.path.join(results, "profile_for_sharing.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(profile) + "\n")

# B- Save the summary tables, with an "About" sheet that explains them
    about = pd.DataFrame({"About this file": [
        f"Made on {date.today()} by organise_bank_data.py from {file_name}.",
        "All values are percentages (of total EAD or of the number of clients). "
        "No IDs, names or amounts.",
        "A client with loans in several groups is counted in each group, "
        "so '% of clients' can add up to more than 100.",
        "EAD-weighted water-stress score = the average water-stress score, weighted by EAD.",
        f"'fewer than {small_group} clients' = yes: be careful before you publish that row.",
        ]})
    with pd.ExcelWriter(os.path.join(results, "summary_for_sharing.xlsx")) as writer:
        about.to_excel(writer, sheet_name="About", index=False)
        for name, table in summary.items():
            table.to_excel(writer, sheet_name=name)

    print()
    print("DONE")
    print("Saved: 03_results/profile_for_sharing.txt and 03_results/summary_for_sharing.xlsx")
    print("You may share the files in 03_results after checking them.")
    print("Never share or copy the files in 01_raw or 02_working.")

# save_results(summary, profile_01 + profile_02 + profile_03 + profile_04, project_folder, file_name, 5)
# %% Water stress project/ Step 5 - Save the results "Call The Function"

profile = profile_01 + profile_02 + profile_03 + profile_04     # All profile text of Steps 1-4

save_results(summary, profile, project_folder, file_name, small_group)
