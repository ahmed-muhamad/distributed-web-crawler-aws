# Distributed Web Crawler and Search Engine on AWS

A fault-tolerant distributed system that crawls web pages, builds a searchable keyword index and serves search queries, deployed across multiple AWS EC2 instances that communicate through Amazon SQS. The project grows in four phases from a single-machine prototype, through an MPI cluster version, to a cloud deployment with a live monitoring dashboard.

| | |
|---|---|
| Course | CSE354 Distributed Computing, Ain Shams University |
| Term | Spring 2025 |
| Stack | Python, AWS (EC2, SQS, S3), MPI (mpi4py), Flask, requests, BeautifulSoup, Whoosh |
| Type | Team project, 4 members |
| My role | System architect |

## Architecture

```
                    +-------------------+
   seed URLs  --->  |   Master node     |  assigns crawl tasks, tracks heartbeats,
                    |   (EC2)           |  re-queues work from failed nodes
                    +---------+---------+
                              |  CrawlQueue (SQS FIFO)
              +---------------+---------------+
              v                               v
      +---------------+               +---------------+
      | Crawler node  |      ...      | Crawler node  |   fetch pages, respect robots.txt,
      | (EC2)         |               | (EC2)         |   extract text and new links
      +-------+-------+               +-------+-------+
              |  ResultQueue (SQS)            |
              +---------------+---------------+
                              v
                    +-------------------+
                    |  Indexer node     |  builds the Whoosh inverted index,
                    |  (EC2)            |  stores it in S3
                    +---------+---------+
                              v
                    +-------------------+
                    |  Flask dashboard  |  search, node status, live logs
                    +-------------------+
```

**Fault tolerance.** Nodes send heartbeats through a dedicated queue. A message that is not processed reappears after the SQS visibility timeout, so if a crawler fails mid-task, another node picks the task up. The master tracks node health and redistributes work.

## Project phases

| Phase | Focus |
|---|---|
| 1 | Master, crawler and indexer roles on one machine |
| 2 | Better URL handling, CSV-based index and keyword search |
| 3 (MPI) | Parallel crawling across processes with `mpi4py` |
| 3 (SQS) | Message-queue distribution on AWS with a first monitoring dashboard |
| 4 | Multi-node EC2 deployment, S3 storage, a dashboard with real-time metrics and logs, search interface |

## Getting started

```sh
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
aws configure                       # AWS credentials
cp .env.example .env                # fill in the queue URLs, bucket and dashboard host
```

Create the AWS resources: an SQS FIFO crawl queue, result and heartbeat queues, an S3 bucket, and EC2 instances with an IAM role that can use them. Then start each role (on its own instance, or locally for testing):

```sh
python Phase_4/app.py              # dashboard and search interface
python Phase_4/master_node.py
python Phase_4/crawler_node.py     # one or more instances
python Phase_4/indexer_node.py
```

Credentials are read from the AWS CLI profile or environment variables and are never stored in the code.

## Repository structure

```
Phase_1/        single-machine prototype
Phase_2/        improved crawler and indexer with search
Phase_3_MPI/    MPI-based distribution
Phase_3_SQS/    first SQS-based version with dashboard
Phase_4/        final EC2 deployment (master, crawler, indexer, dashboard, SQS configuration)
docs/           course project specification
```

## Documentation

- [Course project specification](docs/project-specification.pdf): requirements, phases and deliverables

## Team

| Member | Role |
|---|---|
| Ahmed Mohamed Mostafa | System architect |
| Ahmed Ehab El-Baramony | Crawler lead, testing and documentation |
| Ahmed El-Henawy | Cloud infrastructure lead |
| Mohamed Hassan | Indexer |
