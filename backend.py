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
from alpaca.data.requests import StockLatestQuoteRequest
from alpaca.data.requests import StockSnapshotRequest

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

def get_latest_quote(active_ticker):
    try: 
        request = StockLatestQuoteRequest(symbol_or_symbols = [active_ticker])
        response = client.get_stock_latest_quote(request)
        quote = response[active_ticker]
        
        bid = float(quote.bid_price)
        ask = float(quote.ask_price)
        mid = round((bid+ask)/2, 2) 
        
        return {
            "bid" : bid,
            "ask" : ask,
            "mid" : mid,
            "timestamp" : quote.timestamp
            }
    
    except Exception as e:
        streamlit.error(f"Error fetching latest quote for {active_ticker}: {e}")
        streamlit.stop()

def get_stock_snapshot(active_ticker):
    try: 
        request = StockSnapshotRequest(symbol_or_symbols = [active_ticker])
        snapshot = client.get_stock_snapshot(request)[active_ticker]
        
        # this API call returns multiple dicts:
        latest_price = snapshot.latest_trade.price
        prev_close = snapshot.previous_daily_bar.close
        daily_delta = round(latest_price - prev_close, 2)
        percent_delta = (daily_delta/prev_close) * 100
        
        ask_price = snapshot.latest_quote.ask_price
        bid_price = snapshot.latest_quote.bid_price
        
        return {
            "latest_price" : latest_price,
            "prev_close" : prev_close,
            "daily_delta" : daily_delta,
            "percent_delta" : percent_delta,
            "ask_price" : ask_price,
            "bid_price" : bid_price
            }
        
    except Exception as e:
        streamlit.error(f"Error getting latest snapshot for {active_ticker}: {e}")
        streamlit.stop()

def request_stock_data(active_ticker: str, active_timeframe: str, start_date, end_date):
    delta = end_date - start_date
    range = delta.days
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
            streamlit.toast("Invalid Ticker! ❌")
            streamlit.stop()
        
        streamlit.toast(f"Extracted {range} days of data for ticker {active_ticker}. ✅")    
        streamlit.toast(f"Extracted {len(df)} rows of data. ✅")
        
        return df 
        
    except Exception as e:
       streamlit.error(f"Error fetching stock data: {e}")
       streamlit.toast("Invalid Ticker! ❌")
       return None
        