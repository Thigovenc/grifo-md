# How Spotify works inside

This document gathers what Spotify and its partners have published about the service's architecture: how music reaches the phone, how every click becomes data and how that data becomes Discover Weekly and Wrapped. It is a simplified view, built from public posts and talks from 2013 to 2023. Internal details are not public, and the current state may differ.

## Summary

- The backend is made of **thousands of microservices**, mostly in Java, that talk over gRPC.
- Everything runs on **Google Cloud** since the 2016–2018 migration. Before that, Spotify had its own data centers.
- Audio does not come from the backend: the files sit in **CDNs** and the app downloads pieces of them straight from the edge.
- Every user action becomes an **event**. There are more than 100 billion a day, carried by Cloud Pub/Sub to Cloud Storage and BigQuery.
- Pipelines written in **Scio** on Dataflow turn these events into recommendations, reports and Wrapped.

## Scale

| Metric | Value | Source and year |
|---|---|---|
| Microservices in the backend | more than a thousand | Spotify Engineering, 2018 |
| Services in production on Kubernetes | more than 1,600 | Altoros, 2021 |
| Kubernetes clusters | more than 150 | CNCF, 2021 |
| Events generated per day | more than 100 billion | Spotify Engineering, 2017 |
| Production deploys per day | about 3,000 | DockerCon, 2023 |
| Tracks in the catalog | more than 50 million | Spotify Engineering, 2020 |

## Overview

The system splits into three paths that barely mix:

1. **Control path:** login, search, playlists and "what to play now". It goes through the microservices.
2. **Audio path:** the music file. It comes from the CDNs, without going through the backend.
3. **Data path:** everything the user does becomes an event, and events feed the data pipelines.

```mermaid
flowchart LR
  App[Spotify app] -->|gRPC| Backend[Microservices]
  App -->|HTTPS, file pieces| CDN[Audio CDN]
  App -->|events| PubSub[Cloud Pub/Sub]
  PubSub --> Data[Data pipelines]
  Data --> Backend
```

## Components

### Apps

- **Spotify apps:** phone, desktop, web, TV and car. They talk to the backend for control and download audio straight from the CDNs.

### Service backend

- **Microservices:** the backend handles millions of requests per second, spread over more than a thousand microservices, each one owned by a squad.
- **Apollo:** Spotify's own Java framework for writing services. Most of the backend uses Apollo.
- **gRPC and Envoy:** Spotify replaced its own messaging protocol, Hermes, with gRPC, and started using Envoy instead of home-grown solutions.
- **Account service:** stores users and subscriptions. The switch from Postgres to Cassandra happened with the system running, with calls to the user database wrapped in a REST service.
- **Playlist service:** stores each user's playlists. Cassandra was chosen partly for its flexibility with playlists.
- **Personalization service (UPS):** stores each user's taste profile and is central to the personalization system. It runs on Cassandra.
- **Padlock:** a key management service that stores the keychains of all users and helps squads encrypt personal data.

### Storage

- **Cassandra:** Spotify once ran more than 100 Cassandra clusters in production.
- **Bigtable:** Google's managed database, used by services and as intermediate storage between Dataflow jobs.
- **Cloud Storage:** stores events in hourly batches, plus files and images.
- **BigQuery:** where analysts and data scientists query the events.

### Audio delivery

- **Audio files:** each track is an encoded, encrypted file. The app asks for the file in pieces, with HTTP byte-range requests, and manages its own buffer.
- **Audio CDN:** audio delivery uses several CDNs at once, with Akamai and AWS for critical content. Fastly has also delivered audio for years.
- **CDN for other content:** images, app updates and other files were standardized on Fastly.

### Event delivery

- **Cloud Pub/Sub:** all events are published to Cloud Pub/Sub, with a dedicated topic for each event type. It replaced Kafka in 2016.
- **Event ETL:** consumes the events, groups them in hourly batches, removes duplicates and delivers them to Cloud Storage.

### Data and recommendations

- **Scio on Dataflow:** most data pipelines are written in Scio, a Scala API for Apache Beam, and run on Google Cloud Dataflow.
- **Recommendations:** Discover Weekly, Release Radar and other personalized playlists come out of these pipelines.
- **Wrapped:** the yearly recap runs as one of the largest Dataflow jobs ever run, with Bigtable as intermediate storage between jobs.

### Platform

- **Kubernetes on GKE:** about 40 multi-tenant GKE clusters run the backend and web services. Some services still run on Helios, the old orchestrator.
- **Backstage:** an internal portal that brings together services, pipelines, documentation and tools. It was open-sourced in 2020.

## Flow: pressing play

1. The app asks the backend for the track data: metadata, permissions and where the file is.
2. The app downloads the first pieces of the file straight from the nearest CDN.
3. While it plays, the app fetches the next pieces and starts loading the next track.
4. The key to decrypt the audio comes through an authenticated flow with the backend.
5. Every play, pause and skip becomes an event sent to Cloud Pub/Sub.

```text
App ──► Backend (metadata, permission, key)
App ──► Nearest CDN (file pieces, ~512 kB each)
App ──► Pub/Sub (event: play, pause, skip)
```

## Flow: from click to recommendation

1. The event reaches the topic for its type in Cloud Pub/Sub.
2. The ETL groups events by hour, removes duplicates and writes them to Cloud Storage.
3. Scio pipelines read these batches and compute tastes, counts and recommendations.
4. The results go to Bigtable and BigQuery.
5. Services such as personalization read these results and return the week's playlist to the app.

```scala
// Illustrative Scio pipeline: counts plays per track in one day
val sc = ScioContext()
sc.avroFile[PlayEvent]("gs://events/play/2023-11-01/*.avro")
  .map(e => (e.trackId, 1L))
  .sumByKey
  .saveAsTextFile("gs://aggregates/plays-per-track/2023-11-01")
sc.run()
```

## Timeline

| Year | Change |
|---|---|
| 2014 | Microservices in containers, orchestrated by Helios. End of P2P in audio delivery |
| 2015 | Scio is created. The user database moves from Postgres to Cassandra |
| 2016 | Migration to Google Cloud announced. Events move from Kafka to Cloud Pub/Sub |
| 2016 to 2018 | About 1,200 services and 20,000 data jobs migrated |
| 2018 | Migration from Helios to Kubernetes starts |
| 2019 | Wrapped runs as the largest set of Dataflow jobs in a single campaign |
| 2020 | Backstage is open-sourced. Content CDNs standardized on Fastly |

## Architecture decisions

| Decision | Why | Trade-off |
|---|---|---|
| Buy cloud instead of running data centers | Teams focused on product, not infrastructure | Dependence on a single provider |
| Pub/Sub instead of Kafka | Running Kafka at scale was hard | Less control over the queue |
| Audio straight from the CDNs | Low latency and less load on the backend | Cost and setup of several CDNs |
| Kubernetes instead of Helios | A larger ecosystem than the in-house tool | A long migration, with both running side by side |
| gRPC instead of Hermes | An open standard, with ready-made tools | Migrating more than a thousand services |

## Risks and open questions

- **Many services:** with more than a thousand microservices, knowing who owns what depends on Backstage always being up to date.
- **Personal data everywhere:** deleting a user by calling every service does not scale. That is why Spotify encrypts personal data with per-user keys.
- **Long migrations:** some services still ran on Helios in 2023.
- **Open question:** public posts do not explain how search works or how the metadata catalog is stored today.

## Sources

- [Spotify's Event Delivery: The Road to the Cloud](https://engineering.atspotify.com/2016/3/spotifys-event-delivery-the-road-to-the-cloud-part-iii), Spotify Engineering, 2016
- [Reliable export of Cloud Pub/Sub streams to Cloud Storage](https://engineering.atspotify.com/2017/4/reliable-export-of-cloud-pubsub-streams-to-cloud-storage), Spotify Engineering, 2017
- [Personalization at Spotify using Cassandra](https://engineering.atspotify.com/2015/1/personalization-at-spotify-using-cassandra), Spotify Engineering, 2015
- [Switching user database on a running system](https://engineering.atspotify.com/2015/6/user-database-switch), Spotify Engineering, 2015
- [Scalable User Privacy](https://engineering.atspotify.com/2018/9/scalable-user-privacy), Spotify Engineering, 2018
- [How Spotify Aligned CDN Services](https://engineering.atspotify.com/2020/2/how-spotify-aligned-cdn-services-for-a-lightning-fast-streaming-experience), Spotify Engineering, 2020
- [How Spotify Optimized the Largest Dataflow Job Ever for Wrapped 2020](https://engineering.atspotify.com/2021/2/how-spotify-optimized-the-largest-dataflow-job-ever-for-wrapped-2020), Spotify Engineering, 2021
- [Spotify case study](https://kubernetes.io/case-studies/spotify/), Kubernetes and CNCF
- [Demystifying Kubernetes Platforms with Backstage](https://www.infoq.com/presentations/kubernetes-backstage), InfoQ, 2023
