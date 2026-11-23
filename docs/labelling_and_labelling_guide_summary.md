# Summary of Labelling and Labelling Guides
*Based on the presentation: "Public. Labelling with LLM and Human-in-the-Loop.pdf"*

## 1. The Data Annotation Pipeline
The standard pipeline for labelling data involves four key steps:
*   **Conceptualize the Problem:** Define the target task (e.g., "Does this text pose a risk of harm?").
*   **Annotation Schema:** Define the labels, how they should be applied, and how to handle complex/edge cases.
*   **Instruct Annotators:** Provide annotation guidelines to guide decision-making and label raw data.
*   **Quality Control:** Establish aggregation rules, monitor inter-annotator agreement, and train baseline models.

## 2. Best Practices for Annotation Guidelines (Labelling Guides)
Guidelines are critical for ensuring high-quality human annotation. Best practices include:
*   **Clarity:** Write clear instructions without ambiguities.
*   **Context:** Explain the overall goal of the task and provide necessary generalization.
*   **Balance:** Find the right balance between detailed explanations and conciseness.
*   **Interactivity:** Include tests and interactive elements within the instructions.
*   **Edge Cases:** Provide many "corner" examples to demonstrate how to handle difficult or ambiguous cases.
*   **Formatting:** Use different formats for instructions, such as videos, webinars, and meetings.
*   **Cognitive Load Management:** Because working memory is limited to roughly $7 \pm 2$ items, combine different sections of instructions into single, cohesive contextual blocks, and separate the main task explanation from minor details.
*   **Updates:** Consolidate all updates and changes directly into the instructions for easy reference.

## 3. Human Labelling and Quality Control
Managing human workers requires structured processes to ensure accurate labelling:
*   **Pre-Task Quality Control:** 
    *   Carefully source and select annotators based on education, languages, and past performance.
    *   Use **Onboarding Tasks** (similar to production tasks but with guiding comments) and **Exams** to evaluate annotators before they start.
    *   Rely on Subject Matter Experts/Team Leads to formulate clear instructions, test trial tasks, and oversee the quality manual.
*   **In-Task Quality Control:**
    *   Use control tasks ("honey pots") with known correct answers to evaluate ongoing performance.
    *   Implement anti-fraud rules (e.g., speed checks, CAPTCHA, cursor trajectory).
    *   Apply smart matching techniques to align tasks with the right annotators.
*   **Post-Task Quality Control:**
    *   Audit results using domain experts and aggregate answers for general crowd tasks.
    *   Implement feedback loops between managers, experts, and annotators to continuously improve quality.

## 4. Labelling with LLMs (Auto-Labelling)
LLMs can be used to predict labels for unlabelled text (zero-shot or few-shot classification), reducing costs and time.
*   **Prompt Engineering for Labelling:**
    *   Include the task description, criteria, examples, and request chain-of-thought reasoning.
    *   *Pros:* Minimal setup, highly scalable, and easy to adapt.
    *   *Cons:* LLMs can make mistakes, hallucinate, and propagate inherent biases (e.g., favouring certain input lengths or class frequencies).
*   **Fine-tuning for Labelling:**
    *   Use LoRA (Low-Rank Adaptation) or train new classification heads using a "golden set" of human-labelled examples for domain-specific accuracy.
*   **Active Learning:**
    *   Use LLMs to select the most "informative" or uncertain texts for human annotation, potentially saving up to 90% of annotation costs compared to random sampling.

## 5. Hybrid Labelling Pipelines (LLM + Human-in-the-Loop)
Hybrid pipelines combine the speed of LLMs with the accuracy of human experts.
*   **Workflow:** The LLM performs a first pass. Based on the model's confidence estimation, the system decides whether to accept the label or route it to a human.
*   **Aggregation Strategies:**
    *   **Simple Thresholding:** If LLM confidence is above a threshold, accept it; otherwise, send it to a human.
    *   **Overlap-Based:** Gather both LLM and human labels for uncertain cases and use majority voting or weighted blending.
    *   **Meta-Classifier:** Train a secondary model to predict whether the LLM's label is likely correct or needs human review.
*   **Cost vs. Quality:** Lowering the confidence threshold increases human effort (higher cost, higher quality), while raising it relies more on the LLM (lower cost, higher risk of errors).

## 6. Improving Inter-Annotator Agreement
Because people perceive things subjectively, agreement can be improved by:
*   Providing clear annotation guidelines and few-shot examples.
*   Conducting training and calibration sessions.
*   Measuring agreement metrics.
*   Using iterative feedback and revisions.