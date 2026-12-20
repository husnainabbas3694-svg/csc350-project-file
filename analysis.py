"""
CSC350 Semester Project - Flight Delay Analysis (US, December 2025)

Pipeline: CSV > clean > analyse > chart > present
Run from the project folder:  python analysis.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "data", "raw.csv")
CLEAN = os.path.join(BASE, "data", "clean.csv")
CHARTS = os.path.join(BASE, "charts")
MIN_AIRPORT_FLIGHTS = 1000   # Q2: ignore tiny airports (small samples)
MIN_ROUTE_FLIGHTS = 1        # Q3 uses every route


class DataAnalyzer:
    """Loads the flight data, cleans it, answers 5 questions and draws charts."""

    def __init__(self, raw_path=RAW, clean_path=CLEAN, charts_dir=CHARTS):
        self.raw_path = raw_path
        self.clean_path = clean_path
        self.charts_dir = charts_dir
        self.raw = None
        self.df = None
        os.makedirs(charts_dir, exist_ok=True)

    # ---------- 1. Load and explore ----------
    def load(self):
        self.raw = pd.read_csv(self.raw_path)
        return self.raw

    def explore(self):
        print("shape:", self.raw.shape)
        self.raw.info()
        print(self.raw.describe().T.round(2).to_string())
        return self.raw.isna().sum()

    # ---------- 2. Clean ----------
    def clean(self):
        df = self.raw.copy()

        # text: strip spaces and upper-case codes
        for col in ["carrier", "origin", "dest"]:
            df[col] = df[col].astype(str).str.strip().str.upper()

        # types
        df["month"] = pd.to_datetime(df["month"], errors="coerce")
        df = df.dropna(subset=["month"])

        # duplicates
        self.duplicates_removed = int(df.duplicated().sum())
        df = df.drop_duplicates()

        # Missing arrival-delay values stay NaN: those rows have no arrival
        # observations (all flights cancelled/diverted), so a mean does not exist.
        self.missing_delay_rows = int(df["arr_delay_mean"].isna().sum())

        # Counts that do not add up to `flights` (see README). Keep them visible.
        df["unaccounted_flights"] = df["flights"] - (
            df["on_time"] + df["late_30"] + df["cancelled"] + df["diverted"])

        # rates in percent, computed from counts
        flights = df["flights"].replace(0, np.nan)
        df["on_time_rate_pct"] = (df["on_time"] / flights * 100).round(2)
        df["late_30_rate_pct"] = (df["late_30"] / flights * 100).round(2)
        df["cancelled_rate_pct"] = (df["cancelled"] / flights * 100).round(2)

        df["route"] = df["origin"] + "-" + df["dest"]

        self.df = df
        os.makedirs(os.path.dirname(self.clean_path), exist_ok=True)
        df.to_csv(self.clean_path, index=False)
        print(f"clean.csv saved: {df.shape}, duplicates removed: {self.duplicates_removed}, "
              f"missing delay rows kept: {self.missing_delay_rows}")
        return df

    def _weighted(self, group_cols):
        """Rates weighted by flights (sum of counts / sum of flights)."""
        g = self.df.groupby(group_cols).agg(
            flights=("flights", "sum"), late=("late_30", "sum"),
            cancelled=("cancelled", "sum"), on_time=("on_time", "sum"))
        g["late_pct"] = g["late"] / g["flights"] * 100
        g["cancel_pct"] = g["cancelled"] / g["flights"] * 100
        g["on_time_pct"] = g["on_time"] / g["flights"] * 100
        return g

    # ---------- 3. Answer the 5 questions ----------
    def answer_q1(self):
        """Q1: Which airline is late (30+ min) most often, and does it also cancel most?"""
        g = self._weighted("carrier").sort_values("late_pct", ascending=False)
        self.q1 = g
        return g

    def answer_q2(self):
        """Q2: Which departure airports cancel the largest share of their flights?"""
        g = self._weighted("origin")
        g = g[g["flights"] >= MIN_AIRPORT_FLIGHTS].sort_values("cancel_pct", ascending=False)
        self.q2 = g.head(10)
        return self.q2

    def answer_q3(self):
        """Q3: Do busy routes have fewer late flights than small routes?"""
        routes = self._weighted("route")
        routes["size"] = pd.cut(routes["flights"], [0, 10, 25, 50, 100, 10**9],
                                labels=["1-10", "11-25", "26-50", "51-100", "100+"])
        g = routes.groupby("size", observed=True).agg(
            routes=("flights", "size"), flights=("flights", "sum"),
            late=("late", "sum"))
        g["late_pct"] = g["late"] / g["flights"] * 100
        self.q3 = g
        return g

    def answer_q4(self):
        """Q4: Is the typical delay (median) different from the average (mean)? Why?"""
        d = self.df.dropna(subset=["arr_delay_mean"])
        self.q4 = {
            "mean_of_means": round(float(d["arr_delay_mean"].mean()), 2),
            "median_of_medians": round(float(d["arr_delay_median"].median()), 2),
            "share_rows_mean_above_median": round(float((d["arr_delay_mean"] > d["arr_delay_median"]).mean() * 100), 1),
        }
        return self.q4

    def answer_q5(self):
        """Q5: Are the busiest 10% of routes more punctual than the rest?"""
        routes = self._weighted("route")
        cut = routes["flights"].quantile(0.9)
        busy = routes[routes["flights"] >= cut]
        rest = routes[routes["flights"] < cut]
        self.q5 = {
            "cut_flights": float(cut),
            "busy_routes": int(len(busy)),
            "rest_routes": int(len(rest)),
            "busy_on_time_pct": round(float(busy["on_time"].sum() / busy["flights"].sum() * 100), 2),
            "rest_on_time_pct": round(float(rest["on_time"].sum() / rest["flights"].sum() * 100), 2),
        }
        return self.q5

    # ---------- 4. Charts (each one answers one question) ----------
    def _save(self, fig, name):
        path = os.path.join(self.charts_dir, name)
        fig.tight_layout()
        fig.savefig(path, dpi=130)
        plt.close(fig)
        print("saved", path)

    def chart_q1(self):
        g = self.q1
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.bar(g.index, g["late_pct"], color="#1F5C3F")
        ax.set_title("Q1: Share of flights 30+ min late, by airline (Dec 2025)")
        ax.set_xlabel("Airline code")
        ax.set_ylabel("Late 30+ min (% of flights)")
        self._save(fig, "q1_late_by_airline.png")

    def chart_q2(self):
        g = self.q2.iloc[::-1]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.barh(g.index, g["cancel_pct"], color="#C8102E")
        ax.set_title("Q2: Top 10 departure airports by cancellation rate")
        ax.set_xlabel("Cancelled (% of departing flights)")
        ax.set_ylabel("Origin airport")
        self._save(fig, "q2_cancel_by_airport.png")

    def chart_q3(self):
        g = self.q3
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(g.index.astype(str), g["late_pct"], marker="o", linewidth=2, color="#E5AA24")
        ax.set_title("Q3: Late share falls for routes with more flights")
        ax.set_xlabel("Flights on the route in December (route size)")
        ax.set_ylabel("Late 30+ min (% of flights)")
        ax.grid(alpha=0.3)
        self._save(fig, "q3_late_by_route_size.png")

    def chart_q4(self):
        d = self.df.dropna(subset=["arr_delay_mean"])
        clipped = d["arr_delay_mean"].clip(-30, 120)
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(clipped, bins=60, color="#2789A8")
        ax.axvline(self.q4["mean_of_means"], color="red", linestyle="--", label=f"Mean of means: {self.q4['mean_of_means']} min")
        ax.axvline(self.q4["median_of_medians"], color="green", linestyle="--", label=f"Median of medians: {self.q4['median_of_medians']} min")
        ax.set_title("Q4: Distribution of average arrival delay per route (clipped -30 to 120 min)")
        ax.set_xlabel("Average arrival delay (minutes)")
        ax.set_ylabel("Number of route-carrier rows")
        ax.legend()
        self._save(fig, "q4_delay_distribution.png")

    def chart_q5(self):
        routes = self._weighted("route")
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.scatter(routes["flights"], routes["on_time_pct"], s=8, alpha=0.4, color="#1F5C3F")
        ax.axvline(self.q5["cut_flights"], color="#C8102E", linestyle="--", label="Top 10% busiest routes")
        ax.set_xscale("log")
        ax.set_title("Q5: On-time share vs route size (each dot is a route)")
        ax.set_xlabel("Flights on the route in December (log scale)")
        ax.set_ylabel("On time (% of flights)")
        ax.legend()
        self._save(fig, "q5_ontime_vs_route_size.png")

    # ---------- run everything ----------
    def run(self):
        self.load()
        self.explore()
        self.clean()
        self.answer_q1(); self.answer_q2(); self.answer_q3(); self.answer_q4(); self.answer_q5()
        print("\nQ1\n", self.q1.round(2).to_string())
        print("\nQ2\n", self.q2.round(2).to_string())
        print("\nQ3\n", self.q3.round(2).to_string())
        print("\nQ4", self.q4)
        print("\nQ5", self.q5)
        self.chart_q1(); self.chart_q2(); self.chart_q3(); self.chart_q4(); self.chart_q5()


if __name__ == "__main__":
    DataAnalyzer().run()
