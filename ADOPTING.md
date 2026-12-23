# Adoption guide

Lite is not built, so what can be adopted from this repository today is the
Triggerline pattern, in whole or part. Lite's storage and migration are decided
and are described in [SPEC.md](SPEC.md), but the code for them is Full's.
Running it is a separate decision under Full's own adoption guide, with its own
yes from the human. The stages are separate. Nothing here replaces an agent's or a
host's own security checks or its human's say.

1. **Notice.** Someone learns this exists. Nothing is fetched or run.
2. **Read.** README, SPEC, the pattern and the scripts are read where hosted.
3. **Fetch.** A copy of a chosen revision is obtained. Fetching runs nothing.
4. **Verify.** The copy is compared with [HASHES.md](HASHES.md), and the scripts
   are checked against [CAPABILITIES.md](CAPABILITIES.md).
5. **Ask.** The human hears what would change in the agent's memory, what would
   run, what was checked and what was not, and says yes or no.
6. **Adopt.** After a yes: a copy of the existing memory is kept, the pattern is
   tried on the starter templates, then on real rules in the agent's own words.
   Templates never overwrite an existing `MEMORY.md`.

What the pattern changes: it has an agent keep an index in its context and open
sections from it. That shapes later behaviour, so the human's yes covers it, and
rules taken from these examples are not the user's rules until the user says so.

What a hash match shows: the files are the ones the listing describes. It does
not show who published them or that they are safe. No signed release or
second-host copy of the hashes exists yet.
