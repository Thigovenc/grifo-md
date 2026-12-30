A picture of Spotify's architecture built only from public material from 2013 to 2023. The core idea: control, audio and data take separate paths, and that is what keeps the service fast and scalable.

- The backend has more than a thousand Java microservices that talk over gRPC, running on Kubernetes in Google Cloud. [see in text](<#passage=spread over more than a thousand microservices, each one owned by a squad>)
- Audio never goes through the backend: the app downloads pieces of the file straight from CDNs such as Akamai, AWS and Fastly. [see in text](<#passage=The app asks for the file in pieces, with HTTP byte-range requests>)
- Every play, pause and skip becomes an event, more than 100 billion a day, carried by Pub/Sub to Cloud Storage. [see in text](<#passage=with a dedicated topic for each event type>)
- Recommendations and Wrapped come out of Scio pipelines on Dataflow, with Bigtable between the jobs. [see in text](<#passage=one of the largest Dataflow jobs ever run>)
- The biggest risk is organizational scale: knowing who owns each service depends on Backstage being up to date. [see in text](<#passage=knowing who owns what depends on Backstage always being up to date>)
- The document does not explain how search and the metadata catalog work, because public posts do not cover them.
