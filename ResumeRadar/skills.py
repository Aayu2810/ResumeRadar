# Skill dictionary. Format: "canonical name|alias|alias". Everything is lower case
# and already in the normalised character set (a-z 0-9 + # . / -).

S = {
    "Programming Languages": [
        "python|python3", "java", "javascript|js|ecmascript", "typescript|ts", "c programming", "c++|cpp",
        "c#|csharp", "golang|go language", "rust", "kotlin", "swift", "php", "ruby", "r programming|r language",
        "scala", "matlab", "perl", "dart", "bash", "shell scripting|shell script", "haskell", "julia", "lua",
        "groovy", "assembly", "objective-c",
    ],
    "Web and Frontend": [
        "html", "css", "react|reactjs|react.js", "angular|angularjs", "vue|vuejs|vue.js", "next.js|nextjs",
        "nuxt.js", "svelte", "jquery", "bootstrap", "tailwind css|tailwind", "sass", "webpack", "redux",
        "graphql", "rest api|restful api|rest apis", "ajax", "json", "xml", "responsive design",
        "web accessibility", "progressive web apps", "websockets", "vite",
    ],
    "Databases": [
        "sql", "mysql", "postgresql|postgres", "mongodb|mongo", "redis", "sqlite", "nosql",
        "oracle database|oracle db", "sql server|mssql|ms sql", "cassandra", "elasticsearch|elastic search",
        "dynamodb|dynamo db", "firebase", "mariadb", "neo4j", "database design", "query optimization",
        "data warehousing",
    ],
    "Data Science and AI": [
        "machine learning|ml", "deep learning", "neural networks|neural nets", "nlp|natural language processing",
        "computer vision", "tensorflow", "pytorch|torch", "keras", "scikit-learn|sklearn|scikit learn", "pandas",
        "numpy", "matplotlib", "seaborn", "opencv", "data analysis", "data visualization", "statistics",
        "regression", "classification", "clustering", "reinforcement learning", "transfer learning",
        "feature engineering", "hugging face", "transformers", "large language models|llm|llms",
        "generative ai|genai|gen ai", "prompt engineering", "time series", "recommender systems", "data mining",
        "big data", "apache spark", "hadoop", "tableau", "power bi", "xgboost", "model deployment", "mlops",
        "data cleaning",
    ],
    "Cloud and DevOps": [
        "aws|amazon web services", "azure|microsoft azure", "gcp|google cloud", "docker|dockerfile",
        "kubernetes|k8s", "terraform", "ansible", "jenkins", "ci/cd|cicd|ci cd", "github actions", "gitlab ci",
        "linux", "nginx", "apache", "prometheus", "grafana", "helm", "cloudformation", "aws lambda",
        "serverless", "microservices", "load balancing", "infrastructure as code|iac", "monitoring",
        "site reliability|sre", "openshift", "vagrant", "istio", "cloud computing", "devops",
    ],
    "Computer Science Core": [
        "data structures|dsa", "algorithms", "dynamic programming", "graph algorithms", "operating systems",
        "computer networks|networking", "dbms|database management systems",
        "object oriented programming|oop|oops", "design patterns", "system design", "compiler design",
        "computer architecture", "multithreading", "concurrency", "recursion", "sorting algorithms",
        "string algorithms", "greedy algorithms", "complexity analysis", "distributed systems",
        "software engineering", "discrete mathematics",
    ],
    "Security": [
        "cybersecurity|cyber security", "penetration testing|pentesting|pen testing", "owasp|owasp top 10",
        "network security", "ethical hacking", "cryptography", "encryption", "vulnerability assessment", "siem",
        "firewalls", "malware analysis", "incident response", "oauth", "ssl/tls", "threat modeling",
        "digital forensics",
    ],
    "Mobile and Embedded": [
        "android", "ios", "flutter", "react native", "jetpack compose", "swiftui", "android studio", "xcode",
        "arduino", "raspberry pi", "embedded systems", "microcontrollers", "rtos", "freertos", "i2c", "spi",
        "uart", "bluetooth low energy|ble", "iot|internet of things", "mqtt",
    ],
    "Testing and QA": [
        "selenium", "jest", "pytest", "junit", "cypress", "unit testing", "integration testing",
        "test automation|automation testing", "postman", "mocha", "tdd|test driven development",
        "load testing", "jmeter", "playwright",
    ],
    "Tools and Practices": [
        "git", "github", "gitlab", "bitbucket", "jira", "vs code|vscode|visual studio code", "intellij",
        "pycharm", "eclipse", "jupyter|jupyter notebook", "google colab|colab", "notion", "slack", "trello",
        "figma", "confluence", "agile", "scrum", "kanban", "code review", "version control", "documentation",
        "command line", "vim", "maven", "gradle", "npm", "pip", "swagger",
    ],
    "Soft Skills": [
        "communication|communication skills", "teamwork|team player", "leadership", "problem solving|problem-solving",
        "critical thinking", "time management", "adaptability", "creativity", "collaboration", "analytical skills",
        "attention to detail|detail oriented", "project management", "mentoring",
        "presentation skills|public speaking", "decision making",
    ],
    "More Technologies": [
        "numpy arrays", "ruby on rails|rails|ror", "laravel", "asp.net|aspnet", "flask-sqlalchemy",
        "express|expressjs|express.js", "node.js|nodejs|node js", "django", "flask", "fastapi",
        "spring boot|springboot", "spring", "hibernate", "dotnet|dot net", "symfony", "nestjs", "koa", "deno",
        "socket.io", "rabbitmq", "kafka", "celery", "sqlalchemy", "prisma", "mongoose", "pydantic", "jwt",
        "grpc", "protobuf", "openapi", "three.js|threejs", "d3.js", "chart.js", "electron", "tauri", "unity",
        "unreal engine", "blender", "godot", "opengl", "webgl", "cuda", "mpi", "openmp", "pyspark", "airflow",
        "dbt", "snowflake", "bigquery", "redshift", "databricks", "kibana", "logstash", "splunk", "datadog",
        "new relic", "sentry", "stripe", "twilio", "supabase", "vercel", "netlify", "heroku", "digitalocean",
        "cloudflare", "sagemaker", "wordpress", "shopify", "magento", "drupal", "solidity", "web3", "blockchain", "ethereum",
    ],
}


def build():
    skills, cats, patterns, seen = [], {}, [], set()
    for cat, entries in S.items():
        for e in entries:
            name, *aliases = e.split("|")
            skills.append(name)
            cats[name] = cat
            for p in [name] + aliases:
                if p not in seen:
                    seen.add(p)
                    patterns.append((p, name))
    return skills, cats, patterns


SKILLS, CATS, PATTERNS = build()

if __name__ == "__main__":
    from collections import Counter
    print(len(SKILLS), "skills,", len(PATTERNS), "patterns")
    print(Counter(CATS.values()))
