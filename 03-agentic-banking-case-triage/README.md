# Agentic Banking Case-Triage System

## Project Status

- Status: Planned
- Start Date: December 25, 2026
- Target Completion: December 30, 2026

## Business Problem

Banking service teams process customer requests that require classification, prioritization, case routing and appropriate human review.

## Objective

Develop an agentic AI workflow that analyzes customer requests, determines case categories, invokes relevant tools and supports human-assisted decision-making.

## Proposed Architecture

```mermaid
flowchart TD
    A[Customer Request] --> B[Intake and Validation]
    B --> C[Classification Agent]
    C --> D[Priority Assessment]
    D --> E[Tool Calling]
    E --> F{Human Approval Required?}
    F -->|Yes| G[Human Review]
    F -->|No| H[Case Routing]
    G --> H
    H --> I[Case Summary and Audit Log]
```

## Target Technology Stack

- Python
- LangGraph
- LLM APIs
- Structured Outputs
- Tool Calling
- Human-in-the-Loop
- Logging and Exception Handling

## Implementation Checklist

- [ ] Define synthetic banking use cases
- [ ] Define workflow state
- [ ] Implement classification agent
- [ ] Implement priority assessment
- [ ] Configure agent tools
- [ ] Implement workflow orchestration
- [ ] Implement conditional routing
- [ ] Implement human approval
- [ ] Implement fallback and exception handling
- [ ] Add audit logging
- [ ] Testing and documentation

## Expected Deliverables

- Agentic workflow application
- Tool calling implementation
- Human approval mechanism
- Audit logging
- Fallback and exception handling
- Architecture diagrams
- Test cases and documentation

## Data Privacy

This is an independent personal project using synthetic customer requests and simulated banking workflows.

Implementation artifacts will be published progressively.
