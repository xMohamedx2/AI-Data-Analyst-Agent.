# Sample Prompts for the AI Data Analyst Agent

Use these prompts with any of the three included sample datasets.

---

## 🏭 Factory Defects (`factory_defects.csv`)

| Prompt | What the agent does |
|--------|-------------------|
| "Why did defect rates increase last week?" | Compares weekly rates, identifies spike region, generates line chart |
| "Which production line has the most defects?" | Groups by line_id, bar chart of averages |
| "Compare Day vs Night shift defect rates" | Groups by shift, bar or scatter chart |
| "Detect anomalies in defect rates" | Uses Z-score or IQR method, highlights outliers |
| "Which region consistently performs best?" | Time-series average by region, line chart |
| "Correlate production volume with defect rate" | Scatter chart + correlation coefficient |
| "Create a dashboard summarizing all key metrics" | Multiple charts + metric cards |

---

## 📈 Sales Performance (`sales_performance.csv`)

| Prompt | What the agent does |
|--------|-------------------|
| "Show me the highest performing regions" | Groups by region + total revenue, bar chart |
| "Which salesperson exceeded their target most often?" | Computes target attainment %, table + bar chart |
| "What is the revenue trend over time?" | Time-series line chart by week |
| "Compare revenue by product category" | Pie/bar chart by category |
| "Who has the biggest gap between revenue and target?" | Delta analysis, ranked list |
| "Which week had the best overall performance?" | Weekly total revenue, highlights max |

---

## 🛒 E-Commerce Orders (`ecommerce_orders.csv`)

| Prompt | What the agent does |
|--------|-------------------|
| "What is the return rate by product category?" | Groups by category, computes return %, bar chart |
| "Which country generates the most revenue?" | Aggregate by country, bar chart |
| "What discount level leads to the most revenue?" | Bins discount_pct, computes revenue per bin |
| "Show me top 10 orders by revenue" | Sorts + slices, table output |
| "Which payment method is most popular?" | Count by payment_method, pie chart |
| "Detect any unusually large orders" | Z-score on revenue, flags anomalies |
| "What percentage of Electronics orders were returned?" | Filter + compute ratio |

---

## 🔍 General Analysis Prompts (any dataset)

- `"Describe this dataset"` — Full schema + summary statistics
- `"Show me a correlation heatmap"` — Numeric column correlations
- `"What are the top 5 rows by [column]?"` — Quick sort and slice
- `"Are there any missing values?"` — Null count analysis
- `"Group by [column] and show average [metric]"` — Custom aggregation
- `"Create a dashboard summarizing key metrics"` — Executive overview
