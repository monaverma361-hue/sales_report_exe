from os import error

import pandas as pd



class DataAnalyzer:

    def missing_duplicate(self, df):

        missing_value = df.isnull().sum()

        missing_percentage = (missing_value / len(df)) * 100

        duplicate_index = df[df.duplicated()].index.tolist()

        duplicate_count = len(duplicate_index)

        return (
            missing_value,
            missing_percentage,
            duplicate_count,
            duplicate_index
        )

    def transaction_insight(self, df):

        total_revenue = df["total spent"].sum()

        avg_transaction_value = df["total spent"].mean()

        highest_transaction = df["total spent"].max()

        lowest_transaction = df["total spent"].min()

        return (
            total_revenue,
            avg_transaction_value,
            highest_transaction,
            lowest_transaction
        )

    def sales_analysis(self, df):

        # Category-wise summary
        category_summary = (
            df.groupby("category")
            .agg({
                "total spent": "sum",
                "quantity": "sum"
            })
            .sort_values(by="total spent", ascending=False)
        )

        # Top 5 categories by revenue
        top_5_categories = category_summary.head(5)

        # Total quantity sold
        total_quantity_sold = df["quantity"].sum()

        return (
            top_5_categories,
            total_quantity_sold,
            category_summary
        )

    def payment_summary(self, df):

        payment_summary = (
            df.groupby("payment method")
            .agg({
                "total spent": "sum",
                "quantity": "sum"
            })
            .sort_values(by="total spent", ascending=False)
        )

        return payment_summary
    def time_analysis(self, df):

        # Convert transaction date to datetime
        df["transaction date"] = pd.to_datetime(df["transaction date"],
                                                format="mixed",
                                                dayfirst = True,
                                                errors = "coerce")

        # Remove rows with invalid or missing dates

        df = df.dropna(subset=["transaction date"])
        
        # Create year and month columns
        df["year"] = df["transaction date"].dt.year
        df["month"] = df["transaction date"].dt.month_name()

        # Overall monthly sales (all years combined)
        monthly_sales = (
            df.groupby("month")["total spent"]
            .sum()
            .reindex([
                "January", "February", "March", "April",
                "May", "June", "July", "August",
                "September", "October", "November", "December"
            ])
        )

        # Best-performing month in each year
        best_month_per_year = (
            df.groupby(["year", "month"])["total spent"]
            .sum()
            .reset_index()
            .sort_values("total spent", ascending=False)
            .groupby("year")
            .head(1)
            .sort_values("year")
        )

        return monthly_sales, best_month_per_year
