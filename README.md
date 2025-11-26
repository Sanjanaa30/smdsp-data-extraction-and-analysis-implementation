# 📊 Data Collection System — 4chan & Reddit (Continuous)

Continuously ingests posts from selected **4chan boards** and **Reddit subreddits**, persists them in **PostgreSQL**, and uses **Faktory** for background job processing. Once started, it runs hands-off—collecting data close to when it appears without manual intervention.


## Sources Monitored

### 4chan Boards

| **Board Code** | **Board title**           | **Board description** |
|---|---|---|
| **/pol/** | Politically Incorrect | Discussing and debating politics and current events. |
| **/int/** | International | Exchange of foreign language and culture. |
| **/g/** | Technology | Computer hardware/software, programming, general technology. |
| **/out/** | Outdoors | Survival skills and outdoor activities (e.g., hiking). |
| **/sp/** | Sports | Sports discussion. |

### Reddit Subreddits

| **Subreddit** | **Description** |
|---|---|
| **r/geopolitics** | Global political events, trends, analysis. |
| **r/Outdoors** | Experiences, tips, and discussions about outdoor activities. |
| **r/technology** | News and insights on the latest in technology. |
| **r/AutoGPT** | Discussions around AutoGPT and task automation. |
| **r/ArtificialInteligence** | Advancements and news in AI/ML. |
| **r/sports** | General sports news, discussion, and fan content. |

## 🚀 Features
- Continuous ingestion via long-running Faktory workers  
- 4chan + Reddit collectors with configurable sources  
- Toxicity scoring powered by Google Perspective API.
- PostgreSQL persistence (SQL migrations included)  
- 12-factor style config via `.env`  
- Reproducible Python env with `uv` + `pyproject.toml`  
- Linting with `ruff`


## 📂 Repository Layout

    4chan_crawler/
        │── constants/
        │── modal/
        │── utils/
        │── backfill_enqueue_unscored.py
        │── board_crawler.py
        │── thread_crawler.py
        │── chan_client.py
        │── cold_start_crawler.py
        │── crawler.py
        │── toxicity_consumer.py
        │── migrations/
        │── logs/
    reddit_crawler/
        │── constants/
        │── modal/
        │── utils/
        │── posts_crawler.py
        │── subreddit_crawler.py
        │── reddit_client.py
        │── cold_start_crawler.py
        │── crawler.py
        │── toxicity_consumer.py
        │── migrations/
        │── logs/
    generate_plots/
        │── constants/
        │── utils/
        │── 4chan_post_length_vs_toxicity.py
        │── activity_snapshot.py
        │── ai_modals_keywords_distribution.py
        │── collect_ai_related_posts.py
        │── cross_regional_activity.py
        │── dataset_readability_summary.py
        │── keywords_frequency_over_time.py
        │── mean_toxicity.py    
        │── policy_changes.py
        │── reddit_post_length_vs_toxicity.py
        │── toxicity_by_platform.py           
    pyproject.toml
    .python-version
    uv.lock
    README.md

> - The `migrations/` folders contain SQL files for creating/updating tables. 
> - `logs/` holds runtime logs for each crawler.

## ®️ Prerequisites
- Python **3.13+**
- uv
- Rust, SQLX (to run migrations)
- PostgreSQL/ Timescale-db (or compatible)
- Docker (for **Faktory** and Timescale-db)

## Installing Postgres (Timescale db) install with docker

```bash
# grab the latest timescaledb image
> docker pull timescale/timescaledb-ha:pg17

# create a persistent volume
> docker volume create timescaledb-data

# start up timescaledb in detached mode with the persistent volume
> docker run -d --name timescaledb -p 5432:5432 -e POSTGRES_PASSWORD=password -v timescaledb-data:/var/lib/postgresql/data timescale/timescaledb-ha:pg17

# connect to the server with a psql shell
> docker exec -it timescaledb psql -d "postgres://postgres:password@localhost/postgres"
```

### Postgres Commands

```bash
# List all database
> postgre \l or \list

# Connect to database or use database
> postgre \c <database_name>

# List all the tables
> postgre \dt
```

# sqlx migrations

Create a `.env` file.

We will use this to store various environment variables and secrets that will be treated as if they came in as environment variables in our program.

In your `.env` file, add the line: `DATABASE_URL=postgres://postgres:password@localhost:5432/chan_crawler`

Then run

```bash
# make sure we have created our databse
> sqlx database create

> sqlx database drop

> sqlx migrate add -r --source /path/you/want/migrations "some descriptive name"

# run migrations
> sqlx migrate run 

# revert migrations
> sqlx migrate revert
```

# Installing Faktory  install with docker

```bash
> docker pull contribsys/faktory

> docker volume create faktory-data

> docker run -d -it --name faktory \
  -v faktory-data:/var/lib/faktory/db \
  -e "FAKTORY_PASSWORD=password" \
  -p 127.0.0.1:7419:7419 \
  -p 127.0.0.1:7420:7420 \
  contribsys/faktory \
  /faktory -b :7419 -w :7420
```

Go to [http://localhost:7420] in your browser.

## 📚 Python Dependenices

- **psycopg2**: PostgreSQL database adapter for Python.
- **pyfaktory**: Client for interacting with the Faktory job queue.
- **python**-dotenv: Loads environment variables from .env files.
- **requests**: Simple HTTP library for making requests.
- **ruff**: Fast, linting tool for Python code.
- **dotenv**: Manages environment variables in Python applications.
- **matplotlib**: Comprehensive plotting library for creating static, animated, and interactive visualizations in Python.
- **pandas**: Powerful data analysis toolkit providing fast, flexible data structures like DataFrames for manipulating structured data.

## 🛠️ Tools 
1. **UV**:
   - command-line tool used to simplify the development workflow in Python projects, offering commands for project setup, virtual environments, and syncing dependencies.
      - **uv init**: Initializes a new Python project, setting up required files and configurations.
      - **uv venv**: Creates and manages a virtual environment for the project to isolate dependencies
      - **uv add**: Installs and adds specified dependencies to the project.
      - **uv sync**: Synchronizes project dependencies and ensures everything is up to date.
      ### lint & format
      - **uv run ruff check** : Runs ruff to check Python code for linting issues in the current directory.
      - **uv run ruff format** : Uses ruff to automatically format Python code in the current directory.

2. **Faktory** 
   - Faktory is a background job processing system that allows scheduling and managing queues of tasks across multiple workers. It helps in efficiently handling long-running jobs with support for retries, priorities, and fault tolerance.

3. **Docker** 
   - Docker is a platform for developing, shipping, and running applications in lightweight, portable containers, while TimescaleDB is a time-series database built on PostgreSQL, designed for handling large volumes of time-stamped data efficiently.
    ```bash
    **DOCKER**
      # 1. Status of Docker
         > systemctl status docker

      # 2. List all Docker Containers running
         > docker ps

      # 3. Stop the Docker
         > docker stop <container_id>

      # 4. Removed the container
         > docker rm <container_id>

      # 5. Docker restart
         > docker restart <container_id>
    ```
4. **Google Perspective API**
   - A machine-learning API by Google/Jigsaw that scores text for different types of toxicity to help with moderation.
   - Attributes
      - **toxicity**: Likelihood the text is rude, disrespectful, or harmful.
      - **severe_toxicity**: Stronger, more intense toxicity such as aggressive harassment.
      - **identity_attack**: Attacks targeting a person or group based on identity (race, gender, etc.).
      - **insult**: Direct or indirect insulting, degrading, or mocking language.
      - **threat**: Text that suggests harm or violence toward someone.
      - **profanity**: Use of curse words or vulgar expressions.
      - **sexually_explicit**: Contains explicit or graphic sexual content.
      - **flirtation**: Light romantic or suggestive language.
      - **obscene**: Offensive or indecent content beyond normal profanity.
      - **spam**: Unwanted, repetitive, promotional, or irrelevant messages.
      - **unsubstantial**: Lacks meaningful content; low-effort or empty comments.

## 🏃‍♂️ Running the Crawlers

### 4Chan_crawler
```bash
# 1. Start Faktory for updating new boards
> python3 4chan_crawler/cold_start_crawler.py --update-new-boards
   - Example: python3 4chan_crawler/cold_start_crawler.py --update-new-boards
> python3 4chan_crawler/crawler.py --update-new-boards   

# 2. Start Faktory for collecting posts from a single board
> python3 4chan_crawler/cold_start_crawler.py --collect-posts *<board_1>* 
   - Example: python3 4chan_crawler/cold_start_crawler.py --collect-posts "pol" 
> python3 4chan_crawler/crawler.py --collect-posts *<board_1>*
   - Example: python3 4chan_crawler/crawler.py --collect-posts "pol" 

# 3. Start Faktory for multiple boards
> python3 4chan_crawler/cold_start_crawler.py --collect-posts *<board_1>* *<board_2>*
   - Example: python3 4chan_crawler/cold_start_crawler.py --collect-posts "pol" "int" "g" "out" "sp" 
> python3 4chan_crawler/crawler.py --collect-posts *<board_1>* *<board_2>*
   - Example: python3 4chan_crawler/crawler.py --collect-posts "pol" "int" "g" "out" "sp" 

# 4. Start Faktory for collecting post with toxicity
> python3 4chan_crawler/cold_start_crawler.py --collect-posts *<board_1>* *<board_2>* --score-toxicity
   - Example: python3 4chan_crawler/cold_start_crawler.py --collect-posts "pol" "int" "g" "out" "sp" 
> python3 4chan_crawler/crawler.py --collect-posts *<board_1>* *<board_2>* --score-toxicity
   - Example: python3 4chan_crawler/crawler.py --collect-posts "pol" "int" "g" "out" "sp" 

# 5. Show help
> python3 4chan_crawler/cold_start_crawler.py --help   
> python3 4chan_crawler/crawler.py --help   
```
### Reddit crawler
```bash
# 1. Start Faktory for updating new Subreddit
> python3 reddit_crawler/cold_start_crawler.py *--update-new-subreddit*
   - Example: python3 reddit_crawler/cold_start_crawler.py --update-new-subreddit
> python3 reddit_crawler/crawler.py *--update-new-boards*   
   - Example: python3 reddit_crawler/crawler.py --update-new-subreddit

#2. Start Faktory for collecting posts from a single subreddit
> python3 reddit_crawler/cold_start_crawler.py --collect-posts *<subredit_name2>*
> python3 reddit_crawler/crawler.py --collect-posts "Technology"

#3. Start Faktory for collecting post from multiple Subreddit
> python3 reddit_crawler/cold_start_crawler.py --collect-posts *<subredit_name1>* *<subredit_name2>*
   - Example: python3 reddit_crawler/cold_start_crawler.py --collect-posts "Technology" "geopolitics" "Outdoors"
> python3 reddit_crawler/crawler.py --collect-posts *<subredit_name1>* *<subredit_name2>*
   - Example: python3 reddit_crawler/crawler.py --collect-posts "geopolitics" "technology" "AutoGPT" "sports" "ArtificialInteligence"

#4. Start Faktory for collecting comments from multiple Subreddit
> python3 reddit_crawler/cold_start_crawler.py --collect-comments *<subredit_name1>* *<subredit_name2>*
   - Example: python3 reddit_crawler/cold_start_crawler.py --collect-comments "Technology" "geopolitics" "Outdoors"
> python3 reddit_crawler/crawler.py --collect-comments *<subredit_name1>* *<subredit_name2>*
   - Example: python3 reddit_crawler/crawler.py --collect-comments "geopolitics" "technology" "AutoGPT" "sports" "ArtificialInteligence"

#5. Start Faktory for collecting post from multiple Subreddit with toxicity value
> python3 reddit_crawler/cold_start_crawler.py --collect-posts *<subredit_name1>* *<subredit_name2>*
   - Example: python3 reddit_crawler/cold_start_crawler.py --collect-posts "Technology" "geopolitics" "Outdoors" --score-toxicity
> python3 reddit_crawler/crawler.py --collect-posts *<subredit_name1>* *<subredit_name2>*
   - Example: python3 reddit_crawler/crawler.py --collect-posts "geopolitics" "technology" "AutoGPT" "sports" "ArtificialInteligence" --score-toxicity

#6. Start Faktory for collecting comments from multiple Subreddit with toxicity value
> python3 reddit_crawler/cold_start_crawler.py --collect-comments *<subredit_name1>* *<subredit_name2>*
   - Example: python3 reddit_crawler/cold_start_crawler.py --collect-comments "Technology" "geopolitics" "Outdoors" --score-toxicity
> python3 reddit_crawler/crawler.py --collect-comments *<subredit_name1>* *<subredit_name2>*
   - Example: python3 reddit_crawler/crawler.py --collect-comments "geopolitics" "technology" "AutoGPT" "sports" "ArtificialInteligence" --score-toxicity

#7. Show help
> python3 reddit_crawler/cold_start_crawler.py --help   
> python3 reddit_crawler/crawler.py --help  
``` 



### Generating Plots

1. **activity_snapshot.py**: Generates line graphs for hourly and daily post counts for a given board within a specified date range.
   
   ![Daily Activity](generate_plots/output/Daily_Post_Counts_on__pol__(Nov_1-14,_2025).png)
   ![Hourly Activity](generate_plots/output/Hourly_Post_Counts_on__pol__(Nov_20,_2025).png)

2. **ai_modals_keywords_distribution.py**: Counts AI model keyword mentions and displays their distribution as bar charts across 4chan and Reddit platforms.

3. **ai_sentiment_vader_kde.py**: Computes VADER sentiment polarity scores for AI-related posts and visualizes distribution using KDE plots by platform.
      ![Sentiment Distribution](generate_plots/output/Sentiment_distrubutions_for_AI.jpg)
4. **collect_ai_related_posts.py**: Filters and exports AI-related posts using strict keyword matching with word-boundary detection for short keywords.

5. **combined_post_length_vs_toxicity.py**: Creates side-by-side comparison plots showing post length vs mean toxicity for both 4chan and Reddit platforms with detailed statistics.
   
   ![Combined Post Length Comparison](generate_plots/output/Post_Length_vs_Toxicity_-_4chan_vs_Reddit_Comparison.png)

6. **cross_regional_activity.py**: Analyzes geographic discussion patterns by inferring regions from UTC timestamps and country data, with cross-regional correlation analysis.
   
   ![Cross-Regional Activity](generate_plots/output/Cross-Regional_Post_Activity_Over_Time.png)

7. **dataset_readability_summary.py**: Calculates readability metrics (sentence length, TTR, toxicity correlation, overall scores) and generates comparative bar charts.

   ![Dataset-readability-summary](generate_plots/output/readability_for_ML_usefulness.jpg)

8. **keywords_frequency_over_time.py**: Tracks AI model mentions over time and creates stacked area charts showing temporal trends by model category.
   
   ![AI Model Mentions](generate_plots/output/AI_Model_Mentions_Over_Time_in_Social_Media_(4Chan_and_Reddit).png)

9. **mean_toxicity.py**: Calculates mean toxicity values across all attributes (toxicity, severe_toxicity, insult, etc.) and generates comparative bar charts.
   
   ![Mean Toxicity Comparison](generate_plots/output/Mean_Toxicity_Scores_Comparison_4chan_vs_Reddit.png)

10. **policy_changes.py**: Tracks policy-related keyword mentions around announcement dates and visualizes discussion timeline with multi-platform comparison.
    
    ![Policy Changes Timeline](generate_plots/output/U.S._100%_Additional_Tariff_on_Chinese_Port_Equipment_(Effective_2025-11-09).png)

11. **toxicity_by_platform.py**: Compares mean toxicity levels across different boards/subreddits with post count statistics and platform-wide visualizations.

      ![Averge toxicity by board/subreddit](generate_plots/output/Average_TOXICITY_in_each_Board_Subreddit_(4chan_and_Reddit).png)


## 👋 Data & Ethics
- Respect each platform’s Terms of Service and robots policies.
- Avoid storing sensitive personal data.
- Be transparent about retention and usage in downstream systems.