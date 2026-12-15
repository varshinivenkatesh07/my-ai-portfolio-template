
# Food Delivery Rating Analyzer

## 1. Project Overview

The Food Delivery Rating Analyzer is an AI-based application that analyzes customer ratings and comments from food delivery orders.

It identifies common customer complaints, finds the reasons for low ratings, and suggests ways for restaurants to improve their services.

## 2. Problem Statement

Restaurants receive customer ratings and feedback every day. Manually checking all feedback takes time.

This project uses AI to analyze customer comments and identify problems related to food, delivery, packaging, and price.

## 3. Technologies Used

- Python
- Streamlit
- Pandas
- Groq API
- VS Code

## 4. Dataset

The project uses a CSV dataset named `delivery_ratings.csv`.

It contains 150 sample food delivery orders with the following columns:

- Order ID
- Restaurant
- Cuisine
- Delivery Minutes
- Food Rating
- Delivery Rating
- Customer Comment

## 5. Project Features

1. Upload customer delivery data using CSV.
2. Display customer order details.
3. Calculate average food and delivery ratings.
4. Compare restaurant performance.
5. Identify low-rated orders.
6. Use AI to classify customer complaints.
7. Generate restaurant improvement suggestions.
8. Generate replies to five negative customer comments.
9. Download improvement notes and customer replies.

## 6. AI Workflow

1. The user uploads the CSV dataset.
2. Pandas processes the customer ratings and order details.
3. Orders with food or delivery ratings of 2 or below are selected.
4. Groq AI analyzes the selected customer comments.
5. AI classifies complaints into Food, Delivery, Packaging, Price, or Other.
6. The application creates improvement suggestions.
7. AI generates polite replies to negative customer comments.

## 7. AI Model

Model used: `openai/gpt-oss-120b`

API Provider: Groq

## 8. Responsible AI

- Only low-rated customer comments are sent for AI analysis.
- Only required information is sent to the AI model.
- The API key is stored securely in the `.env` file.
- AI-generated results should be checked before taking business decisions.
- Customer information should be protected.

## 9. Testing

The application is tested for CSV upload, rating calculations, AI complaint classification, improvement notes, and customer replies.

Detailed results are available in `test-log.md`.

## 10. How to Run the Project

Install the required libraries:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app.py
```

## 11. Future Improvements

- Use real customer feedback datasets.
- Add more restaurant performance reports.
- Improve AI complaint classification.
- Provide a dashboard with more visualizations.

## 12. Conclusion

The Food Delivery Rating Analyzer helps restaurants understand customer complaints and improve food quality, delivery service, and customer satisfaction using AI.
