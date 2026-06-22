import os
import psycopg2
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.ticker as ticker

conn = psycopg2.connect (
    dbname = "sql_course",
    user = "postgres",
    password = "pate9gaV!",
    host = "localhost",
    port = "5432"
)

optimal_skills_query = """
SELECT
    skills_dim.skills,
    COUNT(skills_job_dim.job_id) AS demand_count,
    ROUND(AVG(job_postings_fact.salary_year_avg), 0) AS avg_salary
FROM job_postings_fact
INNER JOIN skills_job_dim ON job_postings_fact.job_id = skills_job_dim.job_id
INNER JOIN skills_dim ON skills_job_dim.skill_id = skills_dim.skill_id
WHERE
    job_title_short = 'Data Analyst'
    AND salary_year_avg IS NOT NULL
    AND job_work_from_home = True
GROUP BY
    skills_dim.skill_id
HAVING 
    COUNT(skills_job_dim.job_id) > 10
ORDER BY
    avg_salary DESC;
"""

df_optimal = pd.read_sql_query(optimal_skills_query, conn)

conn.close()

df_optimal.to_csv('data/optimal_skills_cleaned.csv', index=False)
print("Data pipeline executed successfully. CSV generated!")



# Visualisation code
# ==============================================================================
# OPTIMIZED VISUALIZATION CODE
# ==============================================================================

# Set a much cleaner, minimalist style
sns.set_theme(style="ticks")

# Filter out the extreme volume outlier (SQL with 7000+ total rows, or whatever is stretching the graph to 400)
# This lets the rest of the skills actually breathe on the graph!
df_filtered = df_optimal[df_optimal['demand_count'] < 300]

plt.figure(figsize=(12, 8))

# Create the scatter plot with a softer, professional palette
sns.scatterplot(
    data=df_filtered, 
    x='demand_count', 
    y='avg_salary', 
    size='demand_count',  # Size based on demand volume
    sizes=(100, 600),     # Make the bubbles slightly larger and clearer
    hue='avg_salary',     # Color gradient based on salary depth
    palette='Blues',      # Professional monochrome blue theme
    edgecolor='black',    # Distinct borders on the bubbles
    alpha=0.8,
    legend=False
)

# Smarter label positioning logic to completely stop text overlapping
skills_to_label = ['python', 'snowflake', 'go', 'tableau', 'aws']

for index, row in df_filtered.iterrows():
    skill_name = row['skills'].upper()
    if row['skills'] in skills_to_label:
        # Custom offsets depending on the skill name to avoid crowding
        x_offset = 3
        y_offset = 400
        
        if row['skills'] == 'go':
            y_offset = 800  # Push GO slightly higher up
        elif row['skills'] == 'snowflake':
            y_offset = -1200 # Pull Snowflake below its dot to stop colliding with GO

        plt.text(
            row['demand_count'] + x_offset, 
            row['avg_salary'] + y_offset, 
            skill_name, 
            horizontalalignment='left', 
            size=10, 
            color='#2c3e50', 
            weight='bold'
        )

# Add titles and clean up labels
plt.title('Data Analytics Market Sweet Spot: High Demand vs High Salary Tier', fontsize=16, pad=20, weight='bold', color='#1a252f')
plt.xlabel('Market Demand (Number of Remote Job Postings)', fontsize=12, labelpad=10, weight='semibold')
plt.ylabel('Average Annual Salary (USD)', fontsize=12, labelpad=10, weight='semibold')

# Format axes nicely
formatter = ticker.FuncFormatter(lambda x, pos: f"${int(x/1000)}k")
plt.gca().yaxis.set_major_formatter(formatter)

# Despine the top and right borders for a modern look
sns.despine(trim=False)

plt.tight_layout()
plt.savefig('market_sweet_spot.png', dpi=300)
print("A vastly improved plot was successfully saved!")
plt.show()