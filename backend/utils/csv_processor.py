import pandas as pd
import os

class CsvProcessor:
    def __init__(self, csv_file, problem_file=None):
        # Load incident ticket data
        try:
            self.tickets_df = pd.read_csv(csv_file, encoding='utf-8')
        except UnicodeDecodeError:
            self.tickets_df = pd.read_csv(csv_file, encoding='ISO-8859-1')
        self._clean_tickets()

        # Load problem ticket data (CSV instead of Excel)
        self.problem_df = pd.DataFrame()
        if problem_file and os.path.exists(problem_file):
            try:
                self.problem_df = pd.read_csv(problem_file, encoding='utf-8')
                self._clean_problems()
            except Exception as e:
                print(f"⚠️ Error loading problem CSV: {e}")

    def _clean_tickets(self):
        self.tickets_df.fillna("", inplace=True)
        self.tickets_df["Short description"] = self.tickets_df["Short description"].astype(str).str.strip()
        if "Assignment group" in self.tickets_df.columns:
            self.tickets_df["Assignment group"] = self.tickets_df["Assignment group"].astype(str).str.strip()

    def _clean_problems(self):
        self.problem_df = self.problem_df.fillna(value={col: "" if self.problem_df[col].dtype == "object" else 0 for col in self.problem_df.columns})
        self.problem_df["Short description"] = self.problem_df["Short description"].astype(str).str.strip()
        if "Assignment group" in self.problem_df.columns:
            self.problem_df["Assignment group"] = self.problem_df["Assignment group"].astype(str).str.strip()


    def get_ticket_description(self, ticket_number):
        ticket = self.tickets_df[self.tickets_df['Number'] == ticket_number]
        if not ticket.empty:
            return ticket.iloc[0]['Short description']
        return None

    def get_problem_description(self, problem_number: str) -> str:
        row = self.problem_df[self.problem_df["Number"] == problem_number]
        if row.empty:
            return f"No problem found with number {problem_number}"
        return str(row.iloc[0]["Short description"])

    def get_ticket_number(self, description):
        ticket = self.tickets_df[self.tickets_df['Short description'] == description]
        if not ticket.empty:
            return ticket.iloc[0]['Number']
        return None

    def get_tickets(self):
        return self.tickets_df

    def get_problems(self):
        return self.problem_df

    def get_last_notes(self, ticket_number):
        ticket = self.tickets_df[self.tickets_df['Number'] == ticket_number]
        if not ticket.empty and "last_notes" in ticket.columns:
            return ticket.iloc[0]['last_notes']
        return None
    
    def getincident_details(self, ticket_number):
        ticket = self.tickets_df[self.tickets_df['Number'] == ticket_number]
        if not ticket.empty:
            row = ticket.iloc[0]
            return "Close notes: {}\nWork notes: {}\nAdditional comments: {}".format(
                row.get("Close notes", ""),
                row.get("Work notes", ""),
                row.get("Additional comments", "")
            )
        return None
