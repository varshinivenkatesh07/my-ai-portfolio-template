
import streamlit as st
import pandas as pd
import json
import time
import os
from groq import Groq
from dotenv import load_dotenv

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Food Delivery Rating Analyzer",
    page_icon="🍔",
    layout="wide"
)

load_dotenv()

st.title("🍔 Food Delivery Rating Analyzer")
st.write("Analyze customer ratings, find problems and improve restaurant services.")

# ---------------- GROQ CONNECTION ----------------

api_key = os.getenv("GROQ_API_KEY")

try:
    if not api_key:
        api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

if not api_key:
    st.error("Groq API key not found. Please check your .env file.")
    st.stop()

client = Groq(api_key=st.secrets["GROQ_API_KEY"])
MODEL = "openai/gpt-oss-120b"

# ---------------- REQUIRED COLUMNS ----------------

required_columns = [
    "order_id",
    "restaurant",
    "cuisine",
    "delivery_minutes",
    "food_rating",
    "delivery_rating",
    "comment"
]

# ---------------- CSV UPLOAD ----------------

st.header("1. Upload Delivery Dataset")

uploaded_file = st.file_uploader(
    "Upload your delivery_ratings.csv file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

        if df.empty:
            st.error("The uploaded CSV file is empty.")
            st.stop()

        missing_columns = [
            col for col in required_columns if col not in df.columns
        ]

        if missing_columns:
            st.error(f"Missing columns: {missing_columns}")
            st.stop()

        for col in ["delivery_minutes", "food_rating", "delivery_rating"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        if df[["food_rating", "delivery_rating"]].isna().any().any():
            st.error("Some food or delivery ratings are missing or invalid.")
            st.stop()

        if not df["food_rating"].between(1, 5).all():
            st.error("Food ratings must be between 1 and 5.")
            st.stop()

        if not df["delivery_rating"].between(1, 5).all():
            st.error("Delivery ratings must be between 1 and 5.")
            st.stop()

        df["comment"] = df["comment"].fillna("").astype(str)
        df["restaurant"] = df["restaurant"].fillna("Unknown")

        # ---------------- DATA PREVIEW ----------------

        st.success("Dataset uploaded successfully!")

        st.subheader("Dataset Preview")
        st.dataframe(df.head(10), use_container_width=True)

        # ---------------- SCORECARDS ----------------

        st.header("2. Overall Rating Analysis")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Orders", len(df))

        with col2:
            st.metric(
                "Average Food Rating",
                round(df["food_rating"].mean(), 2)
            )

        with col3:
            st.metric(
                "Average Delivery Rating",
                round(df["delivery_rating"].mean(), 2)
            )

        # ---------------- RESTAURANT ANALYSIS ----------------

        st.subheader("Restaurant-wise Average Ratings")

        restaurant_summary = df.groupby("restaurant").agg(
            Average_Food_Rating=("food_rating", "mean"),
            Average_Delivery_Rating=("delivery_rating", "mean")
        ).round(2)

        st.dataframe(restaurant_summary, use_container_width=True)

        st.bar_chart(restaurant_summary)

        # ---------------- DELIVERY TIME ANALYSIS ----------------

        st.subheader("Delivery Time and Customer Ratings")

        delivery_summary = (
            df.groupby("delivery_minutes")["delivery_rating"]
            .mean()
            .reset_index()
            .sort_values("delivery_minutes")
        )

        st.line_chart(
            delivery_summary.set_index("delivery_minutes")
        )

        # ---------------- LOW-RATED ORDERS ----------------

        st.header("3. AI Root Cause Analysis")

        low_rated = df[
            (df["food_rating"] <= 2) |
            (df["delivery_rating"] <= 2)
        ].copy()

        st.write(f"Low-rated orders found: **{len(low_rated)}**")

        st.dataframe(low_rated, use_container_width=True)

        if st.button("Analyze Customer Comments"):

            if low_rated.empty:
                st.warning("No low-rated orders found.")
                st.session_state["ai_results"] = pd.DataFrame()

            else:
                comments = low_rated[
                    low_rated["comment"].str.strip() != ""
                ]

                results = []

                progress = st.progress(0)
                status = st.empty()

                batches = [
                    comments.iloc[i:i + 5]
                    for i in range(0, len(comments), 5)
                ]

                for batch_number, batch in enumerate(batches):

                    prompt_comments = []

                    for _, row in batch.iterrows():
                        prompt_comments.append({
                            "order_id": str(row["order_id"]),
                            "comment": row["comment"]
                        })

                    prompt = f"""
                    Classify each customer complaint into exactly one category:
                    Food, Delivery, Packaging, Price, Other.

                    Return only a valid JSON array.
                    Each item must contain order_id and category.

                    Example:
                    [
                      {{"order_id": "101", "category": "Delivery"}}
                    ]

                    Customer comments:
                    {json.dumps(prompt_comments)}
                    """

                    try:
                        response = client.chat.completions.create(
                            model=MODEL,
                            messages=[
                                {
                                    "role": "system",
                                    "content": "You are a customer complaint classification assistant."
                                },
                                {
                                    "role": "user",
                                    "content": prompt
                                }
                            ],
                            max_tokens=500,
                            temperature=0
                        )

                        answer = response.choices[0].message.content

                        parsed = json.loads(answer)

                        for item in parsed:
                            category = item.get("category", "Other")

                            if category not in [
                                "Food", "Delivery", "Packaging",
                                "Price", "Other"
                            ]:
                                category = "Other"

                            results.append({
                                "order_id": str(item.get("order_id", "")),
                                "AI Category": category
                            })

                    except Exception as e:
                        st.error(f"AI classification error: {e}")
                        st.stop()

                    progress.progress(
                        (batch_number + 1) / len(batches)
                    )

                    status.write(
                        f"Analyzed batch {batch_number + 1} of {len(batches)}"
                    )

                    if batch_number < len(batches) - 1:
                        time.sleep(3)

                result_df = pd.DataFrame(results)

                # Empty comments are assigned Other
                empty_comments = low_rated[
                    low_rated["comment"].str.strip() == ""
                ]

                for _, row in empty_comments.iterrows():
                    result_df = pd.concat([
                        result_df,
                        pd.DataFrame([{
                            "order_id": str(row["order_id"]),
                            "AI Category": "Other"
                        }])
                    ], ignore_index=True)

                low_rated["order_id"] = low_rated["order_id"].astype(str)

                final_results = low_rated.merge(
                    result_df,
                    on="order_id",
                    how="left"
                )

                final_results["AI Category"] = (
                    final_results["AI Category"].fillna("Other")
                )

                st.session_state["ai_results"] = final_results
                st.success("Root cause analysis completed!")

        # ---------------- DISPLAY AI RESULTS ----------------

        if "ai_results" in st.session_state:

            ai_results = st.session_state["ai_results"]

            if not ai_results.empty:

                st.subheader("Root Cause Results")
                st.dataframe(ai_results, use_container_width=True)

                st.subheader("Root Cause Summary")

                category_counts = (
                    ai_results["AI Category"]
                    .value_counts()
                    .rename_axis("Category")
                    .reset_index(name="Number of Complaints")
                )

                st.bar_chart(
                    category_counts.set_index("Category")
                )

                # ---------------- IMPROVEMENT NOTE ----------------

                st.header("4. Restaurant Improvement Notes")

                if st.button("Generate Improvement Note"):

                    summary = (
                        ai_results.groupby(
                            ["restaurant", "AI Category"]
                        )
                        .size()
                        .reset_index(name="Complaint Count")
                    )

                    prompt = f"""
                    You are a restaurant improvement advisor.

                    Study this complaint summary:
                    {summary.to_json(orient="records")}

                    Write a simple improvement note for the restaurants.
                    Give exactly 3 practical actions.
                    Focus on the most common customer problems.
                    Use simple English.
                    """

                    try:
                        response = client.chat.completions.create(
                            model=MODEL,
                            messages=[
                                {
                                    "role": "user",
                                    "content": prompt
                                }
                            ],
                            max_tokens=500,
                            temperature=0.3
                        )

                        note = response.choices[0].message.content

                        st.session_state["improvement_note"] = note

                    except Exception as e:
                        st.error(f"Could not generate improvement note: {e}")

                if "improvement_note" in st.session_state:

                    st.write(st.session_state["improvement_note"])

                    st.download_button(
                        "Download Improvement Note",
                        st.session_state["improvement_note"],
                        file_name="improvement_note.txt"
                    )

                # ---------------- CUSTOMER REPLIES ----------------

                st.header("5. AI Replies to Negative Customer Comments")

                st.write(
                    "Generate polite replies for the 5 most negative customer comments."
                )

                if st.button("Generate 5 Customer Replies"):

                    # Select orders with the lowest rating first
                    negative_comments = ai_results.copy()

                    negative_comments["lowest_rating"] = (
                        negative_comments[
                            ["food_rating", "delivery_rating"]
                        ].min(axis=1)
                    )

                    negative_comments["average_rating"] = (
                        negative_comments[
                            ["food_rating", "delivery_rating"]
                        ].mean(axis=1)
                    )

                    negative_comments = negative_comments[
                        negative_comments["comment"].str.strip() != ""
                    ]

                    negative_comments = negative_comments.sort_values(
                        ["lowest_rating", "average_rating"],
                        ascending=[True, True]
                    ).head(5)

                    if negative_comments.empty:
                        st.warning("No customer comments are available.")
                    else:

                        customer_data = negative_comments[
                            [
                                "order_id",
                                "restaurant",
                                "comment",
                                "food_rating",
                                "delivery_rating"
                            ]
                        ].to_dict(orient="records")

                        prompt = f"""
                        You are a polite customer service assistant.

                        Write one short, friendly and professional reply
                        for each customer complaint below.

                        Apologize for the customer's experience.
                        Address the actual problem mentioned.
                        Do not make false promises.
                        Do not invent refunds or compensation.

                        Return only a valid JSON array.
                        Each item must contain order_id and reply.

                        Customer complaints:
                        {json.dumps(customer_data)}
                        """

                        try:
                            response = client.chat.completions.create(
                                model=MODEL,
                                messages=[
                                    {
                                        "role": "system",
                                        "content": "You write helpful and polite customer service replies."
                                    },
                                    {
                                        "role": "user",
                                        "content": prompt
                                    }
                                ],
                                max_tokens=1000,
                                temperature=0.4
                            )

                            answer = response.choices[0].message.content
                            replies = json.loads(answer)

                            reply_df = pd.DataFrame(replies)

                            st.session_state["customer_replies"] = reply_df

                        except Exception as e:
                            st.error(f"Could not generate customer replies: {e}")

                if "customer_replies" in st.session_state:

                    reply_df = st.session_state["customer_replies"]

                    st.subheader("Generated Customer Replies")

                    st.dataframe(reply_df, use_container_width=True)

                    download_text = reply_df.to_csv(index=False)

                    st.download_button(
                        "Download Customer Replies",
                        download_text,
                        file_name="customer_replies.csv",
                        mime="text/csv"
                    )

    except Exception as e:
        st.error(f"Unable to read the CSV file: {e}")

else:
    st.info("Please upload your delivery_ratings.csv file to begin.")
