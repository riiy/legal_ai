# Specification: AI Case Analysis Enhancement

## Overview
This track focuses on improving the depth and transparency of the AI-generated legal case analysis. Currently, the system provides a general analysis; this enhancement will add specialized legal field detection (e.g., Labor Law, Criminal Law, Civil Law) and provide detailed justifications for the predicted success rates.

## Objectives
- Automatically identify the specific legal field(s) relevant to a case.
- Provide a clear, bulleted explanation for the "Success Rate" prediction.
- Improve the structure of the AI prompt and response to ensure consistency.

## User Stories
- **As a User**, I want to know exactly why the AI thinks my case has a certain success rate so I can understand my legal standing better.
- **As a User**, I want the AI to recognize the specific legal category of my problem to ensure the advice is tailored.

## Technical Requirements
- **Backend**: Update `ai_service.py` to refine the OpenAI prompt.
- **Schema**: Update `CaseAnalysis` Pydantic models to include `legal_field` and `success_justification`.
- **Frontend**: Update `CaseAnalysis.tsx` to display the new fields with appropriate styling.

## Acceptance Criteria
- AI analysis response includes a `legal_field` string.
- AI analysis response includes a `success_justification` list of strings.
- The frontend displays these new fields clearly.
- Backend unit tests verify that the AI service correctly parses these new fields.
