# -*- coding: utf-8 -*-
"""
Created on Fri Dec 11 21:11:32 2026

@author: kvill
"""

import streamlit

from backend import request_stock_data
from backend import get_latest_quote
from backend import get_stock_snapshot

from datetime import date, datetime, timedelta

streamlit.set_page_config(
    page_title = "LarperView [alpha build]",
    page_icon = "🚀📈",
    layout = "wide",
    menu_items = {
        'About' : "Created with Anaconda, Spyder, Python 3.13, Alpaca API & hours of reading documentation.",
        'Report a bug': "https://github.com/tendiesassetmgmt"
        }
    )

# STOCK-TICKER / TIMEFRAME INPUT BOXES
with streamlit.container(
        key = "cont-input-params",
        horizontal_alignment = "left",
        border = True,
        width = 300
        ):
    # TEXT BOX FOR TICKER SELECTION
    active_ticker = streamlit.text_input(
        "Stock Ticker", 
        placeholder = "AAPL, NVDA, etc...",
        value = "AAPL", 
        key = "ticker-input",
        width = 300
        ).upper().strip() # upper case and get rid of spaces
    # DROPDOWN MENU FOR TIMEFRAME SELECTION
    active_timeframe = streamlit.selectbox(
        "Timeframe",
        ("1M", "5M", "10M", "15M", "30M", "1H", "2H", "4H", "1D", "1W"),
        key = "timeframe-input",
        width = 150,
        index = 9 #defaults to daily chart
        )
    # CALENDAR INPUT FOR START DATE OF DATAFRAME
    start_date = streamlit.date_input(
        "Start Date",
        value = date(2016,1,1),
        #alpaca API only goes back to this date for all stocks
        min_value = date(2016,1,1),
        key = "start-date-input"
        )
    # CALENDAR INPUT FOR END DATE OF DATAFRAME
    end_date = streamlit.date_input(
        "End Date",
        value = datetime.today(),
        min_value = date(2016,1,1),
        key = "end-date-input"
        )
        
    #streamlit.toast(active_ticker)
    #streamlit.toast(active_timeframe)
    
df = request_stock_data(
    active_ticker,  
    active_timeframe,
    start_date,
    end_date    
    )

quote = get_latest_quote(active_ticker)
snapshot = get_stock_snapshot(active_ticker)

streamlit.dataframe(df)
#streamlit.write(snapshot)
#streamlit.write(quote)

# STOCK LIVE QUOTE / DAY OLHC BOX
with streamlit.container(
        key = "cont-olhc-data",
        horizontal_alignment = "left",
        border = True,
        width = 300
        ):
    streamlit.metric(
        label = f"{active_ticker} Latest Quote:",
        value = round((quote["ask"] + quote["bid"])/2, 2),
        delta = f"{snapshot['percent_delta']:.2f}%",
        delta_color = "normal",
        format = "%,.2f",
        border = True
        )
    
    # bid & ask from quote
    bid, ask = streamlit.columns(2)
    bid.caption(f"Bid: ${quote['bid']: .2f}")
    ask.caption(
        f"Ask: ${quote['ask']: .2f}",
        text_alignment = "right"
        )
    
    














