import os
import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Configure Gemini with the loaded API key
if not api_key:
    st.error("API key not found. Please make sure .env file contains GEMINI_API_KEY.")
    st.stop()

genai.configure(api_key=api_key)

# ========== Data Cleaning Function ==========
def clean_shopify_reviews(file):
    if file.name.endswith(".csv"):
        df = pd.read_csv(file)
    elif file.name.endswith(".xlsx"):
        df = pd.read_excel(file)
    else:
        raise ValueError("Unsupported file format")

    # Standardize timestamps
    df['Timestamp'] = pd.to_datetime(df['Timestamp'], errors='coerce')

    # Clean product/category fields
    df['Product Name'] = df['Product Name'].astype(str).str.strip().str.title()
    df['Product Category'] = df['Product Category'].astype(str).str.strip().str.title()

    # Drop short/empty reviews
    df = df[df['Review Content'].notna()]
    df = df[df['Review Content'].astype(str).str.strip().str.len() > 10]

    # Clean ratings
    df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')
    df['Rating'] = df['Rating'].fillna(-1).astype(int)

    # Clean order value
    df['Order Value'] = pd.to_numeric(df['Order Value'], errors='coerce')
    df['Order Value'] = df['Order Value'].fillna(df['Order Value'].median())

    # Fill missing fulfillment status
    df['Fulfillment Status'] = df['Fulfillment Status'].fillna('Unknown')

    return df

# ========== Gemini Q&A ==========
def ask_gemini_about_data(df, question):
    sample = df.sample(min(len(df), 100)).to_dict(orient="records")

    prompt = f"""
You are a data analyst assistant. A user has uploaded a Shopify review dataset.
Based on this sample data, answer the question below as clearly and insightfully as possible.

Data sample:
{sample}

Question:
{question}
    """

    model = genai.GenerativeModel("gemini-pro")
    response = model.generate_content(prompt)
    return response.text.strip()

# ========== Streamlit App ==========
st.set_page_config(layout="wide")
st.title("🛍️ Shopify Review Insights Explorer (Gemini-powered)")

uploaded_file = st.file_uploader("📤 Upload Shopify Reviews (CSV or Excel)", type=["csv", "xlsx"])

if uploaded_file:
    try:
        df = clean_shopify_reviews(uploaded_file)

        # --- Filters ---
        with st.expander("🔍 Apply Filters"):
            country = st.selectbox("🌎 Filter by Country", ["All"] + sorted(df['Shipping Country'].dropna().unique()))
            rating_range = st.slider("⭐ Rating Range", 1, 5, (1, 5))

            if country != "All":
                df = df[df['Shipping Country'] == country]
            df = df[df['Rating'].between(rating_range[0], rating_range[1])]

        st.success("✅ Data cleaned and filtered!")
        st.dataframe(df.head())

        # --- Q&A ---
        user_question = st.text_input("💬 Ask a question about the data:")

        if st.button("Ask Gemini"):
            with st.spinner("🤖 Thinking..."):
                try:
                    answer = ask_gemini_about_data(df, user_question)
                    st.markdown(f"**Answer:** {answer}")
                except Exception as e:
                    st.error(f"❌ Gemini Error: {str(e)}")

    except Exception as e:
        st.error(f"❌ Failed to process file: {str(e)}")
