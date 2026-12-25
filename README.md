<div align="center">

<p align="center">
  <img src="images/banner.png" width="100%" /><br>
</p>

**[Overview](#overview)** • **[Features](#key-features)** • **[Architecture](#system-architecture)** • **[Tech Stack](#tech-stack)** • **[Getting Started](#getting-started)**

</div>

## Overview

<b>Agent 247</b> is an AI-powered quick-service food discovery and recommendation agent designed to help users find, compare and choose food items based on their preferences, budget and nutritional requirements.

It combines structured food information, semantic retrieval and customer review intelligence to deliver relevant, contextual and explainable food recommendations through natural-language interactions.

## The Problem <b>Agent 247</b> Seeks to Solve
Choosing what to eat from the wide range of quick-service food options can be overwhelming.

Users often need to navigate multiple menus, compare prices, understand nutritional information and go through customer reviews before making a decision.

Some common challenges include:

- **Information Overload:** Finding suitable food among numerous menu options.
- **Fragmented Information:** Prices, nutritional details and customer feedback are often presented separately.
- **Difficult Comparisons:** Evaluating food items based on budget, nutrition, portion size and customer feedback.
- **Lack of Personalization:** Finding options that align with individual preferences and dietary requirements.

## The Solution

**Agent 247** simplifies quick-service food discovery through an intelligent conversational interface. Users can describe their preferences in natural language and receive relevant, personalized recommendations.

### Key Features

```mermaid
%%{init: {
    "theme": "base",
    "flowchart": {
        "nodeSpacing": 30,
        "rankSpacing": 50,
        "curve": "basis"
    },
    "themeVariables": {
        "fontFamily": "Arial, Helvetica, sans-serif",
        "fontSize": "13px",
        "lineColor": "#FF3B30"
    }
}}%%

flowchart TD
    Core(["Agent 247<br/>Conversational Engine"])

    Core --> F1["<b>Food Discovery</b><br/>Find food by preferences<br/>and budget"]
    Core --> F2["<b>Nutritional Recommendations</b><br/>Match items to<br/>nutritional goals"]
    Core --> F3["<b>Review Intelligence</b><br/>Summarize and understand<br/>customer feedback"]
    Core --> F4["<b>Food Comparison</b><br/>Compare price, nutrition,<br/>and reviews"]

    style Core fill:#FF3B30,stroke:#FF3B30,color:#FFFFFF,stroke-width:2px
    style F1 fill:#242424,stroke:#555555,color:#FFFFFF,stroke-width:1.5px
    style F2 fill:#242424,stroke:#555555,color:#FFFFFF,stroke-width:1.5px
    style F3 fill:#242424,stroke:#555555,color:#FFFFFF,stroke-width:1.5px
    style F4 fill:#242424,stroke:#555555,color:#FFFFFF,stroke-width:1.5px

    linkStyle default stroke:#FF3B30,stroke-width:1.5px
```

### How <b>Agent 247</b> Works for the User

```mermaid
flowchart TD
    A(["What are you craving?"]) --> B["Tell Agent 247 your preferences"]
    B --> C["Understand your needs"]
    C --> D["Explore matching food options"]

    D --> E["Check prices & nutrition"]
    D --> F["Understand customer reviews"]

    E --> G["Compare shortlisted options"]
    F --> G

    G --> H["Get personalized recommendations"]
    H --> I(["Make an informed food choice"])

    classDef startEnd fill:#151515,stroke:#FF3B30,color:#FF3B30,stroke-width:2px
    classDef standard fill:#242424,stroke:#555555,color:#FFFFFF,stroke-width:1px
    classDef highlight fill:#FF3B30,stroke:#FF3B30,color:#FFFFFF,stroke-width:2px

    class A,I startEnd
    class B,C,D,E,F,G standard
    class H highlight

    linkStyle default stroke:#FF3B30,stroke-width:1.5px
```

## System Architecture

```mermaid
%%{init: {
    "theme": "base",
    "flowchart": {
        "htmlLabels": true,
        "nodeSpacing": 35,
        "rankSpacing": 50,
        "curve": "linear"
    },
    "themeVariables": {
        "fontFamily": "Oswald, sans-serif",
        "primaryColor": "#242424",
        "primaryTextColor": "#FFFFFF",
        "primaryBorderColor": "#555555",
        "lineColor": "#FF3B30",
        "tertiaryColor": "#151515",
        "clusterBkg": "#1B1B1B",
        "clusterBorder": "#777777",
        "edgeLabelBackground": "#151515",
        "titleColor": "#FFFFFF"
    }
}}%%

flowchart TD
    User(["User Query"])
    UI["Gradio Interface"]
    Router["Intent Classifier<br/>(DistilBERT)"]

    User --> UI
    UI --> Router

    Router --> FoodRoute["FOOD_QUERY"]
    Router --> GeneralRoute["GENERAL"]
    Router --> ScopeRoute["OUT_OF_SCOPE"]

    FoodRoute --> Agent

    subgraph AgentLoop ["Agent Orchestration"]
        direction TD

        Agent["AGENT 247<br/>Custom ReAct Agent"]
        LLM["GenLLM Decision"]
        Action{"Next Action?"}

        Agent --> LLM
        LLM --> Action

        Action -->|Tool Call| Tools["Food Retrieval Tools"]
        Action -->|Finish| Final["Final Response"]
        Action -->|Clarification| Clarify["Request Missing Information"]

        Tools --> SQLTool["Structured Retrieval Tool"]
        Tools --> RAGTool["Semantic Retrieval Tool"]

        SQLTool --> SQLite[("SQLite")]
        RAGTool --> Chroma[("ChromaDB")]

        SQLite --> SQLResult["Structured Data<br/>Food Items, Prices & Nutrition"]
        Chroma --> RAGResult["Relevant Documents<br/>Food Descriptions & Reviews"]

        SQLResult --> Observation["Tool Observation"]
        RAGResult --> Observation

        Observation --> Agent
    end

    GeneralRoute --> General["General Response<br/>(GenLLM)"]
    ScopeRoute --> Redirect["Polite Redirection"]

    Final --> UI
    Clarify --> UI
    General --> UI
    Redirect --> UI

    UI --> Response(["Agent Response"])

    subgraph DataLayer ["Food Knowledge & Data Layer"]
        direction TD

        Catalogue["Food Catalogue & Restaurant Data"]
        Reviews["Food Descriptions & Customer Reviews"]

        Catalogue --> Preprocess["Data Preprocessing"]
        Reviews --> Preprocess

        Preprocess --> Structured["Structured Records"]
        Preprocess --> TextDocs["Text Documents"]

        Structured --> SQLite
        TextDocs --> Chunking["Document Chunking"]
        Chunking --> Embeddings["Embedding Model"]
        Embeddings --> Chroma

        SQLite -.-> IDs["Consistent Food IDs"]
        Chroma -.-> IDs
    end

    %% Branding
    style User fill:#151515,stroke:#FF3B30,color:#FF3B30,stroke-width:2px
    style Response fill:#151515,stroke:#FF3B30,color:#FF3B30,stroke-width:2px

    style Agent fill:#FF3B30,stroke:#FF3B30,color:#FFFFFF,stroke-width:2px

    style FoodRoute fill:#151515,stroke:#FF3B30,color:#FF3B30,stroke-width:2px
    style GeneralRoute fill:#151515,stroke:#777777,color:#FFFFFF
    style ScopeRoute fill:#151515,stroke:#777777,color:#FFFFFF

    style Action fill:#151515,stroke:#FF3B30,color:#FFFFFF,stroke-width:2px
    style SQLite fill:#151515,stroke:#FF3B30,color:#FFFFFF,stroke-width:2px
    style Chroma fill:#151515,stroke:#FF3B30,color:#FFFFFF,stroke-width:2px

    style UI fill:#242424,stroke:#555555,color:#FFFFFF
    style Router fill:#242424,stroke:#555555,color:#FFFFFF
    style General fill:#242424,stroke:#555555,color:#FFFFFF
    style Redirect fill:#242424,stroke:#555555,color:#FFFFFF
    style LLM fill:#242424,stroke:#555555,color:#FFFFFF
    style Tools fill:#242424,stroke:#555555,color:#FFFFFF
    style SQLTool fill:#242424,stroke:#555555,color:#FFFFFF
    style RAGTool fill:#242424,stroke:#555555,color:#FFFFFF
    style SQLResult fill:#242424,stroke:#555555,color:#FFFFFF
    style RAGResult fill:#242424,stroke:#555555,color:#FFFFFF
    style Observation fill:#242424,stroke:#555555,color:#FFFFFF
    style Final fill:#242424,stroke:#555555,color:#FFFFFF
    style Clarify fill:#242424,stroke:#555555,color:#FFFFFF

    style Catalogue fill:#202020,stroke:#777777,color:#FFFFFF
    style Reviews fill:#202020,stroke:#777777,color:#FFFFFF
    style Preprocess fill:#202020,stroke:#777777,color:#FFFFFF
    style Structured fill:#202020,stroke:#777777,color:#FFFFFF
    style TextDocs fill:#202020,stroke:#777777,color:#FFFFFF
    style Chunking fill:#202020,stroke:#777777,color:#FFFFFF
    style Embeddings fill:#202020,stroke:#777777,color:#FFFFFF
    style IDs fill:#202020,stroke:#777777,color:#FFFFFF

    linkStyle default stroke:#FF3B30,stroke-width:1.5px     
```

## Model Evaluation

### 1. Intent Router

The Agent 247 intent router uses a fine-tuned DistilBERT model with LoRA to classify user queries into three intent classes: `FOOD_QUERY`, `GENERAL` and `OUT_OF_SCOPE`.

#### Evaluation Setup

| Parameter | Value |
|---|---|
| Base Model | `distilbert-base-uncased` |
| Fine-tuning | LoRA |
| Dataset Size | 1,500 samples |
| Training Set | 1,200 samples (80%) |
| Test Set | 300 samples (20%) |
| Test Samples per Class | 100 |

#### Classification Report

<p align="center">
  <img src="images/intent_router_metrics.svg" width="100%"/>
</p>

#### Confusion Matrix

<p align="center">
  <img src="images/Intent_Router_Confusion_Matrix.svg" width="100%"/>
</p>

> [!NOTE]
> Evaluation was performed on a custom-labelled, stratified held-out test set. Real-world performance may vary.

## Database Design

Agent 247 uses **SQLite** to store structured restaurant, food catalogue and customer review data.

The database consists of three tables: `restaurants`, `food_items` and `food_reviews`.

### Entity Relationship Diagram

```mermaid
%%{init: { "theme": "dark" }}%%

erDiagram
    direction LR

    RESTAURANTS ||--o{ FOOD_ITEMS : offers
    FOOD_ITEMS ||--o{ FOOD_REVIEWS : receives

    RESTAURANTS {
        int restaurant_id PK
        text restaurant_name
        text location
    }

    FOOD_ITEMS {
        int food_id PK
        int restaurant_id FK
        text food_name
        text description
        text category
        text dietary_type
        real price
        real calories
        real protein
        real carbohydrates
        real fat
        real fibre
    }

    FOOD_REVIEWS {
        int review_id PK
        int food_id FK
        text review_text
        real rating
        text source
    }
```

### Database Tables & Attributes

#### 1. `restaurants`

Stores information about restaurants available in Agent 247's food catalogue.

| Attribute | Data Type | Description |
|---|---|---|
| `restaurant_id` | INTEGER | Primary key identifying each restaurant. |
| `restaurant_name` | TEXT | Name of the restaurant. |
| `location` | TEXT | Restaurant location. |

#### 2. `food_items`

Stores food catalogue information, including descriptions, prices and nutritional values.

| Attribute | Data Type | Description |
|---|---|---|
| `food_id` | INTEGER | Primary key identifying each food item. |
| `restaurant_id` | INTEGER | Foreign key referencing `restaurants`. |
| `food_name` | TEXT | Name of the food item. |
| `description` | TEXT | Description of the food item. |
| `category` | TEXT | Food category, such as Burger, Wrap or Beverage. |
| `dietary_type` | TEXT | Dietary classification, such as Vegetarian or Non-Vegetarian. |
| `price` | REAL | Price of one food item. |
| `calories` | REAL | Calories per item. |
| `protein` | REAL | Protein per item (g). |
| `carbohydrates` | REAL | Carbohydrates per item (g). |
| `fat` | REAL | Fat per item (g). |
| `fibre` | REAL | Fibre per item (g). |

#### 3. `food_reviews`

Stores customer feedback associated with individual food items.

| Attribute | Data Type | Description |
|---|---|---|
| `review_id` | INTEGER | Primary key identifying each review. |
| `food_id` | INTEGER | Foreign key referencing `food_items`. |
| `review_text` | TEXT | Original customer review. |
| `rating` | REAL | Customer rating (0–5), if available. |
| `source` | TEXT | Platform or source from which the review was obtained. |

> [!NOTE]
> Nutritional values are recorded per food item, where one item represents one serving.
> Missing nutritional values and ratings may be stored as `NULL`.