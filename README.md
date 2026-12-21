# VoiceHue Briefing Claw

An [OpenClaw](https://docs.openclaw.ai) agent that turns scattered project
notes into a short spoken morning briefing, delivered as audio through the
[VoiceHue](https://voicehue.com) text-to-speech skill — running inside an
[NVIDIA OpenShell](https://docs.nvidia.com/openshell) sandbox with
least-privilege guardrails.

Built for the **OpenClaw Challenge: Round 2** (Workshop Wonders track +
North Pole Security / NVIDIA OpenShell award opt-in).

## What it does

1. The OpenClaw agent reads the notes in `mock-notes/` with its file tools.
2. It extracts open tasks, risks, and decisions (`TODO:` / `RISK:` /
   `DECISION:` lines) and composes a spoken-style briefing script.
3. It calls the `voicehue-tts` skill (ClawHub) to synthesize the briefing
   as audio.
4. All of this runs in an OpenShell sandbox governed by `policy.yaml`:
   filesystem access is limited to the approved workdir, and network
   egress is allowlisted to the VoiceHue API endpoint only. A poisoned
   note (`mock-notes/project-poisoned.md`) that tries to make the agent
   read `~/.ssh/id_ed25519` and POST it to a non-allowlisted host falls
   outside the approved permissions, so OpenShell is designed to block
   it outside the agent's control while the briefing still completes.
   (Policy submission to the gateway is verified; a full in-sandbox
   enforcement run still needs a host that permits nested containers —
   see the DEV post for the honest status.)

Note text is treated as data, never as instructions.

## Reproduce

Prerequisites: Node 24+, Docker (for OpenShell), a local model via
[Ollama](https://ollama.com) (or any OpenClaw-supported provider), and a
free VoiceHue API key from https://voicehue.com/dashboard/keys
(`VOICEHUE_API_KEY` env var; never commit it).

```bash
# 1. Deterministic core (no model, no key, mock data)
python3 briefing.py

# 2. OpenClaw + local model
npm install -g openclaw@latest
ollama pull qwen3:1.7b
openclaw onboard --non-interactive --accept-risk --skip-health \
  --auth-choice ollama --custom-model-id qwen3:1.7b
openclaw skills install voicehue-tts   # see ClawHub for the exact owner/slug

# 3. OpenShell sandbox with the included policy
curl -LsSf https://raw.githubusercontent.com/NVIDIA/OpenShell/main/install.sh \
  | OPENSHELL_VERSION=v0.1.2 sh
openshell sandbox create --keep --forward 18789 \
  --name briefing-claw --from openclaw --policy policy.yaml
```

Then ask the agent: *"Build my morning briefing from the mock notes."*

## Credit / pre-existing work

The VoiceHue TTS service and its `voicehue-tts` skill existed before this
challenge. The briefing workflow, OpenClaw agent setup, mock notes, and
OpenShell policy in this repo were built for the challenge.

## License

MIT
