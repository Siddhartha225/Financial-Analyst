from __future__ import annotations

from dataclasses import dataclass
from io import StringIO

import pandas as pd

NSE_NIFTY50_CSV_URL = "https://archives.nseindia.com/content/indices/ind_nifty50list.csv"


@dataclass(frozen=True)
class NiftyConstituent:
    company_name: str
    industry: str
    symbol: str

    @property
    def yahoo_ticker(self) -> str:
        return f"{self.symbol}.NS"


FALLBACK_SYMBOLS: tuple[NiftyConstituent, ...] = (
    NiftyConstituent("Adani Enterprises Ltd.", "Metals & Mining", "ADANIENT"),
    NiftyConstituent("Adani Ports and Special Economic Zone Ltd.", "Services", "ADANIPORTS"),
    NiftyConstituent("Apollo Hospitals Enterprise Ltd.", "Healthcare", "APOLLOHOSP"),
    NiftyConstituent("Asian Paints Ltd.", "Consumer Durables", "ASIANPAINT"),
    NiftyConstituent("Axis Bank Ltd.", "Financial Services", "AXISBANK"),
    NiftyConstituent("Bajaj Auto Ltd.", "Automobile and Auto Components", "BAJAJ-AUTO"),
    NiftyConstituent("Bajaj Finance Ltd.", "Financial Services", "BAJFINANCE"),
    NiftyConstituent("Bajaj Finserv Ltd.", "Financial Services", "BAJAJFINSV"),
    NiftyConstituent("Bharat Electronics Ltd.", "Capital Goods", "BEL"),
    NiftyConstituent("Bharti Airtel Ltd.", "Telecommunication", "BHARTIARTL"),
    NiftyConstituent("Cipla Ltd.", "Healthcare", "CIPLA"),
    NiftyConstituent("Coal India Ltd.", "Oil Gas & Consumable Fuels", "COALINDIA"),
    NiftyConstituent("Dr. Reddy's Laboratories Ltd.", "Healthcare", "DRREDDY"),
    NiftyConstituent("Eicher Motors Ltd.", "Automobile and Auto Components", "EICHERMOT"),
    NiftyConstituent("Eternal Ltd.", "Consumer Services", "ETERNAL"),
    NiftyConstituent("Grasim Industries Ltd.", "Construction Materials", "GRASIM"),
    NiftyConstituent("HCL Technologies Ltd.", "Information Technology", "HCLTECH"),
    NiftyConstituent("HDFC Bank Ltd.", "Financial Services", "HDFCBANK"),
    NiftyConstituent("HDFC Life Insurance Company Ltd.", "Financial Services", "HDFCLIFE"),
    NiftyConstituent("Hindalco Industries Ltd.", "Metals & Mining", "HINDALCO"),
    NiftyConstituent("Hindustan Unilever Ltd.", "Fast Moving Consumer Goods", "HINDUNILVR"),
    NiftyConstituent("ICICI Bank Ltd.", "Financial Services", "ICICIBANK"),
    NiftyConstituent("ITC Ltd.", "Fast Moving Consumer Goods", "ITC"),
    NiftyConstituent("Infosys Ltd.", "Information Technology", "INFY"),
    NiftyConstituent("InterGlobe Aviation Ltd.", "Services", "INDIGO"),
    NiftyConstituent("JSW Steel Ltd.", "Metals & Mining", "JSWSTEEL"),
    NiftyConstituent("Jio Financial Services Ltd.", "Financial Services", "JIOFIN"),
    NiftyConstituent("Kotak Mahindra Bank Ltd.", "Financial Services", "KOTAKBANK"),
    NiftyConstituent("Larsen & Toubro Ltd.", "Construction", "LT"),
    NiftyConstituent("Mahindra & Mahindra Ltd.", "Automobile and Auto Components", "M&M"),
    NiftyConstituent("Maruti Suzuki India Ltd.", "Automobile and Auto Components", "MARUTI"),
    NiftyConstituent("Max Healthcare Institute Ltd.", "Healthcare", "MAXHEALTH"),
    NiftyConstituent("NTPC Ltd.", "Power", "NTPC"),
    NiftyConstituent("Nestle India Ltd.", "Fast Moving Consumer Goods", "NESTLEIND"),
    NiftyConstituent("Oil & Natural Gas Corporation Ltd.", "Oil Gas & Consumable Fuels", "ONGC"),
    NiftyConstituent("Power Grid Corporation of India Ltd.", "Power", "POWERGRID"),
    NiftyConstituent("Reliance Industries Ltd.", "Oil Gas & Consumable Fuels", "RELIANCE"),
    NiftyConstituent("SBI Life Insurance Company Ltd.", "Financial Services", "SBILIFE"),
    NiftyConstituent("Shriram Finance Ltd.", "Financial Services", "SHRIRAMFIN"),
    NiftyConstituent("State Bank of India", "Financial Services", "SBIN"),
    NiftyConstituent("Sun Pharmaceutical Industries Ltd.", "Healthcare", "SUNPHARMA"),
    NiftyConstituent("Tata Consultancy Services Ltd.", "Information Technology", "TCS"),
    NiftyConstituent("Tata Consumer Products Ltd.", "Fast Moving Consumer Goods", "TATACONSUM"),
    NiftyConstituent("Tata Motors Passenger Vehicles Ltd.", "Automobile and Auto Components", "TMPV"),
    NiftyConstituent("Tata Steel Ltd.", "Metals & Mining", "TATASTEEL"),
    NiftyConstituent("Tech Mahindra Ltd.", "Information Technology", "TECHM"),
    NiftyConstituent("Titan Company Ltd.", "Consumer Durables", "TITAN"),
    NiftyConstituent("Trent Ltd.", "Consumer Services", "TRENT"),
    NiftyConstituent("UltraTech Cement Ltd.", "Construction Materials", "ULTRACEMCO"),
    NiftyConstituent("Wipro Ltd.", "Information Technology", "WIPRO"),
)


def parse_constituents_csv(content: str) -> list[NiftyConstituent]:
    frame = pd.read_csv(StringIO(content))
    return [
        NiftyConstituent(
            company_name=str(row["Company Name"]),
            industry=str(row["Industry"]),
            symbol=str(row["Symbol"]),
        )
        for _, row in frame.iterrows()
    ]


def load_constituents_from_nse() -> list[NiftyConstituent]:
    frame = pd.read_csv(NSE_NIFTY50_CSV_URL)
    return [
        NiftyConstituent(
            company_name=str(row["Company Name"]),
            industry=str(row["Industry"]),
            symbol=str(row["Symbol"]),
        )
        for _, row in frame.iterrows()
    ]

