# -*- coding: utf-8 -*-
"""
Created on Fri Dec 11 21:43:44 2026

@author: kvill
"""
#------------------------------------------------
#1) load .env file from alpaca api
#2) create client using api keys

#------------------------------------------------

import os
from datetime import date, datetime, timedelta
from dotenv import load_dotenv

import streamlit

from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.data.timeframe import TimeFrameUnit

from alpaca.data.enums import Adjustment 

load_dotenv()
client = StockHistoricalDataClient(
    os.getenv("ALPACA_API_KEY"),
    os.getenv("ALPACA_SECRET_KEY"))
    
def get_active_ticker():
    return streamlit.session_state["ticker-input"].upper().strip()

def get_active_timeframe():
    tf = streamlit.session_state["timeframe-input"]
    time_interval = int(tf[:-1])
    unit = tf[-1].upper()
    match unit:
        case 'M':
            return TimeFrame(time_interval, TimeFrameUnit.Minute)
        case 'H':
            return TimeFrame(time_interval, TimeFrameUnit.Hour)
        case 'D':
            return TimeFrame(time_interval, TimeFrameUnit.Day)
        case 'W':
            return TimeFrame(time_interval, TimeFrameUnit.Week)
    
def get_active_start_date():
    return streamlit.session_state["start-date-input"]

def get_active_end_date():
    return streamlit.session_state["end-date-input"]


@streamlit.cache_data(ttl=300) #cached data expires after 5 mins
def request_stock_data(active_ticker: str, active_timeframe: str, start_date, end_date):
    try:
        request = StockBarsRequest(
            symbol_or_symbols = [active_ticker],
            timeframe = get_active_timeframe(),
            start = start_date, 
            end = end_date,
            adjustment = Adjustment.SPLIT
            )
        
        df = client.get_stock_bars(request).df
        
        if df.empty:
            streamlit.toast("Dataframe returned empty!❌")
            streamlit.stop()
        
        return df 
        
    except Exception as e:
       streamlit.error(f"Error fetching stock data: {e}")
       return None
        