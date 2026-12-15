
# Test Log – Food Delivery Rating Analyzer

## 1. Functional Testing

| Test No. | Test Case | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| 1 | Upload valid CSV file | File should upload successfully | File uploaded successfully | Pass |
| 2 | Upload empty CSV file | Show an error message | Not tested | Pending |
| 3 | Upload CSV with missing columns | Show missing column error | Not tested | Pending |
| 4 | Display dataset preview | Show first 10 rows | First 10 rows displayed | Pass |
| 5 | Calculate total orders | Display correct order count | 150 orders displayed | Pass |
| 6 | Calculate average ratings | Display average food and delivery ratings | Ratings calculated successfully | Pass |
| 7 | Restaurant-wise analysis | Display average ratings for each restaurant | Analysis displayed successfully | Pass |
| 8 | Identify low-rated orders | Select orders with rating 2 or below | Low-rated orders identified | Pass |
| 9 | AI root cause analysis | Classify customer complaints | Categories generated successfully | Pass |
| 10 | Generate improvement note | Give 3 improvement actions | Improvement note generated | Pass |
| 11 | Generate customer replies | Generate replies for 5 negative comments | Replies generated successfully | Pass |
| 12 | Download improvement note | Download text file | File downloaded successfully | Pass |
| 13 | Download customer replies | Download CSV file | File downloaded successfully | Pass |
| 14 | Empty customer comment | Handle empty comment safely | Not tested | Pending |
| 15 | Food praised but delivery rated 1 | Identify delivery problem | Not tested | Pending |

## 2. Manual AI Label Checking

Manually check at least 15 AI-generated complaint labels.

Record whether each label is correct or incorrect.

| Order No. | AI Category | Manual Result |
|---|---|---|
| 1 | To be checked | Pending |
| 2 | To be checked | Pending |
| 3 | To be checked | Pending |
| 4 | To be checked | Pending |
| 5 | To be checked | Pending |
| 6 | To be checked | Pending |
| 7 | To be checked | Pending |
| 8 | To be checked | Pending |
| 9 | To be checked | Pending |
| 10 | To be checked | Pending |
| 11 | To be checked | Pending |
| 12 | To be checked | Pending |
| 13 | To be checked | Pending |
| 14 | To be checked | Pending |
| 15 | To be checked | Pending |

## 3. Prompt Improvement

Original prompt:
Classify customer complaints into Food, Delivery, Packaging, Price or Other.

Improved prompt:
Read the complete customer comment carefully. Identify the main problem mentioned by the customer. If the food is praised but delivery is poor, classify it as Delivery. Choose only one category from Food, Delivery, Packaging, Price or Other.

Retest Result:
To be tested and recorded after comparing the original and improved prompts.

## 4. Testing Summary

- Functional features tested: 10
- Pending tests: 5
- AI labels manually checked: Pending
- Prompt improvement retest: Pending
