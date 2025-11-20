import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.types import *
from datetime import datetime, timedelta
import pandas as pd
import psycopg2
import streamlit as st
import warnings
warnings.filterwarnings("ignore")

def make_connnection():
    cnxn = psycopg2.connect(dbname='reporting', host='reporting-cluster-prod.cpoohejqzjyl.us-east-1.redshift.amazonaws.com',
                            port='5439', user='roreporting', password='ya#hnai246IcloP')
    cur = cnxn.cursor()
    return cnxn

@st.cache_data
def fetch_trips_data():
    query = """
    SELECT
        tl.id trip_id,
        tl.start_date travel_date,
        tl.tp transport_provider,
        tl.trip_name,
        tl.trip_status,
        tl.first_stop_eta,
        tl.last_stop_eta,
        mrl."name" master_route_name
    FROM
        trip_latest tl
    LEFT JOIN
        route_latest rl ON tl.route_id = rl.route_id
    LEFT JOIN
        master_route_latest mrl ON rl.master_route_id = mrl.master_route_id -- Corrected Join
    --limit 1000;
    WHERE
        tl.start_date >= CURRENT_DATE - INTERVAL '30 days';
    """
    cnxn = make_connnection()
    trips_data = pd.read_sql(query, cnxn)
    cnxn.close()
    trips_data.to_csv('data/trips_data.csv', index=False)
    return trips_data

@st.cache_data
def fetch_pax_data():
    query = """
    select a.id trip_id
    , a.start_date travel_date
    , cast(b.order_time as date) order_date
    , a.tp transport_provider
    , mrl."name" master_route_name
    , zcs.trip_type
    , a.trip_status
    , sum(b.adults) bookings
      from trip_latest a
      left join order_latest b on a.id = b.up_id
      left join route_latest rl on a.route_id = rl.route_id
      left join master_route_latest mrl on rl.master_route_id = mrl.master_route_id
      left join zz_cross_sales zcs on a.id = zcs.trip_id
      where a.start_date >= current_date - interval '700 days'
      group by 1,2,3,4,5,6,7;
    """
    cnxn = make_connnection()
    pax_data = pd.read_sql(query, cnxn)
    cnxn.close()
    pax_data.to_csv('data/pax_data.csv', index=False)
    return pax_data