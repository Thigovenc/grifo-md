An inside look at Nubank in December 2026: what it sells, which languages and technologies it runs on, how its parts fit together and how a card purchase moves through them. The design rests on small Clojure services, Kafka events and Datomic, with the whole bank copied into shards.

- Nubank serves 143 million customers in Brazil, Mexico and Colombia, and launched in the US in September 2026. [see in text](<#trecho=143 million (about 120 million in Brazil, 16.6 million in Mexico, 6.1 million in Colombia)>)
- The backend is thousands of services written mostly in Clojure, a functional language; Nubank even bought the company behind it. [see in text](<#trecho=In 2020 Nubank bought Cognitect, the company behind Clojure and Datomic>)
- Services talk through Kafka, which carried 72 billion events a day in 2025. [see in text](<#trecho=it carried 72 billion events a day>)
- Datomic keeps every past fact, so the bank can see what the data said at any moment. [see in text](<#trecho=you can always see what the data looked like at any moment>)
- Card purchases are approved by an in-house authorizer outside AWS, so they work even if the cloud fails. [see in text](<#trecho=so purchases keep working even when the cloud has a problem>)
- The Flutter app gets most screens from the server, so changes ship in minutes, not weeks. [see in text](<#trecho=a change reaches customers in minutes instead of 4–5 weeks>)
- Open: how Pix is wired inside Nubank and what the card authorizer stores its data in today. [see in text](<#trecho=no public source describes the services between the app and SPI>)
