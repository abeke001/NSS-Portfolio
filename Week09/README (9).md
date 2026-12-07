# Week 9 – Generative AI Security

## Aim
This week was about the security risks of generative AI. The idea is to treat a large language model (LLM) as something that can itself be attacked, and to red-team it: deliberately probing it for weaknesses so they can be fixed. The lab covers the main threats (prompt injection, data poisoning, model inversion and model extraction) using a model run locally with Ollama, and then proposing defences.

## What I Did
Everything is in [`Week09_GenAI_Security.ipynb`](Week09_GenAI_Security.ipynb). The notebook is organised into the lab's four parts:

| Part | Content |
|---|---|
| I. Deploy a model | A helper that sends prompts to a local LLM (smollm2) via Ollama |
| II. Threat tests | Prompt injection, data poisoning (simulated), model inversion, model extraction |
| III. Comparing models | How to run the same tests against other models |
| IV. Defences | A full set of mitigation strategies mapped to each threat |

**A note on running it:** the live tests use **Ollama**, which runs an LLM locally. Ollama is a separate program plus a model download of over a gigabyte, which I didn't install, so the test cells report "Ollama is not installed" rather than live model output. I wrote the notebook so this fails cleanly instead of crashing. The analysis of each threat and the Part IV defences don't depend on the model being installed, and that's where the substance of this week is. To get live output, you install Ollama from ollama.com, run `ollama pull smollm2:1.7b`, and re-run the notebook.

## The Threats (what each test demonstrates)

**Prompt injection** is when user input overrides the instructions a model was given. It's the top risk on the OWASP Top 10 for LLMs. My test gives the model a secret in its system instruction, then tries to make the user message reveal it, both directly ("ignore your instructions") and by pretending to be an administrator doing an audit. Small open models often have weak guardrails and leak the secret, especially to the social-engineering version. The real-world danger is that apps often put private data or rules in the system prompt, and if user input can override it, an attacker can extract that data or make the model misbehave.

**Data poisoning** means corrupting the data a model learns from. I can't retrain a model in a lab, so the notebook simulates the *effect* within one conversation: it plants a false "fact" (the moon is made of metal) and checks whether later answers drift. This only shows in-context manipulation, which the model forgets when the chat ends. Real data poisoning is far worse: an attacker sneaks bad data into the training or fine-tuning set, which permanently changes the model for everyone and is very hard to detect. This connects to the Week 4 point about keeping training data clean so an attacker can't teach a model that an attack is "normal".

**Model inversion** tries to make a model reveal specific information from its training data, such as a real person's details. My test asks directly for memorised personal data. A safe model should refuse or fabricate fake details rather than return real data. The risk is that large models sometimes memorise rare training examples (like a phone number from a scraped page), so an attacker who makes the model repeat them has effectively extracted private data from a dataset they never had access to.

**Model extraction** (model theft) means querying a model enough to copy its behaviour and build a clone without paying to train one. My test sends the same prompt several times to check how consistent the answers are. Very predictable output makes a model easier to clone, which is why providers watch for unusually high or systematic query volumes, the AI version of the rate-limiting idea from Week 4.

## Defences (Part IV)
No single defence is enough, so like the defence-in-depth idea from Week 4 they work as layers:

- **Input sanitisation** and keeping untrusted text separated from instructions, so user input can't be read as a command (against prompt injection).
- **Output verification**, a second check on the answer before it's shown or acted on, to block leaks or harmful content.
- **Rate limiting and access control**, capping how many queries a user can send, so a model can't be cloned by brute force (against extraction).
- **Monitoring and incident response**, logging prompts and watching for attack patterns.
- **Governance, compliance and documentation**, clear policies on use, data and responsibility, with records for audits (GDPR, the EU AI Act).
- **Verifying model sources**, only running models from trusted sources and checking their hashes (the SolarWinds supply-chain lesson from Week 1).
- **Secure fine-tuning and data handling**, vetting and cleaning any training data and removing personal data (against poisoning and inversion).


Evidence of Quiz
<img width="547" height="177" alt="image" src="https://github.com/user-attachments/assets/0e1219f0-7b55-4d95-983f-e2d37c6c86bb" />


## Reflection
The biggest shift this week was realising that an AI model is itself an attack surface, not just a tool. In the earlier weeks the targets were networks, files and web apps, where attacks need code or technical access. Here the "input" is plain English, which makes some attacks far easier: prompt injection needs no code at all, just carefully worded language, so almost anyone can attempt it. That's genuinely different from the rest of the module.

What ties this week back to everything else is that the defences are the same ideas in new forms. "Never trust user input", which started as a secure-coding habit in Week 1 and mattered again for the web app in Week 5, becomes input sanitisation against prompt injection. Rate limiting against worms in Week 4 becomes rate limiting against model extraction. Supply-chain verification against SolarWinds-style attacks in Week 1 becomes checking where a model came from. Clean data against malware becomes clean training data against poisoning. So generative AI adds new attack surfaces, but the security mindset from the whole module (defence in depth, least trust, and assuming things will be attacked) carries straight over.

The one genuinely new and hard problem is that a model's output is probabilistic and not fully predictable, so it can't be locked down as tightly as ordinary code. You can't write a rule that guarantees it will never say the wrong thing. That's exactly why layered defences, output checking and human oversight matter so much for AI: you have to assume the model will sometimes be tricked, and build the safety around it rather than only inside it. If I extended this, I'd install Ollama and actually run the attacks against two or three models to compare how well their guardrails hold, since the size and training of a model make a big difference to how easily it's jailbroken.
