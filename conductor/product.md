# Product Definition: AI Legal Assistant (AI Legal APP)

## Project Overview
An AI-powered legal consultation platform that simplifies access to legal advice. It leverages AI to provide preliminary case analysis and matches users with appropriate legal professionals, all powered by an integrated points-based incentive system.

## Target Users
- **General Users**: Individuals or small businesses seeking accessible and affordable preliminary legal analysis and guidance.
- **Lawyers**: Legal professionals looking to discover new cases, connect with potential clients, and utilize platform tools for preliminary case assessment.
- **Administrators**: Platform managers responsible for overseeing user/lawyer accounts, managing content, and ensuring the smooth operation of the marketplace and points economy.

## Core Goals
- **Accessibility**: Provide affordable, high-quality preliminary legal analysis.
- **Efficiency**: Streamline the process of connecting users with relevant legal professionals.
- **Incentivization**: Drive platform engagement through a robust points-based economy.

## Key Features

### User Experience (The 4-Step Process)
1.  **Problem Description**: A guided AI chat interface that helps users articulate their legal issues. Users can also use voice input.
2.  **Evidence Submission**: Intelligent suggestions for required evidence with an interactive checklist (drag-and-drop to mark available/missing) and an easy upload interface.
3.  **AI Case Analysis**: Deep analysis generating a report with:
    - Case summary
    - Legal field identification (used for precision lawyer matching)
    - Win rate prediction with justifications
    - Simulated verdict prediction
    - Actionable next steps
4.  **Lawyer Recommendation**: Intelligent matching with specialized lawyers using a **weighted scoring system** (expertise, verification, location, and rating).

### Lawyer Portal
- **Case Marketplace**: Access to a "public pool" of analyzed cases.
- **Direct Leads**: Receive direct inquiries from users who chose to contact the lawyer from their recommendations.
- **Case Unlocking**: Lawyers use points to unlock detailed case analysis and user contact information.
    - **Public Pool**: Standard point-based unlock.
    - **Direct Leads**: Free unlock (0-point transaction recorded for audit) to incentivize direct user engagement.
- **Professional Verification**: License and identity verification system via email.
- **Point Management**: Daily check-ins to earn points and a recharge system.

### Admin Dashboard
- **Platform Analytics**: Dashboard for monitoring user/lawyer growth and point economy health.
- **Management**: User and lawyer management tools, including **Dynamic System Settings** for point economy configuration.

### Points Economy
Points values for earning and spending are **dynamically configurable** by administrators via the dashboard.
- **Earning Scenarios**:
    - Registration bonuses for users and lawyers.
    - Daily check-ins.
    - Referral/Invitation rewards.
- **Spending Scenarios**:
    - Users: Case analysis (AI token-based consumption).
    - Lawyers: Unlocking case details and contact information (based on case value ratios).

### Security & Integrity
- **Email Verification**: Mandatory for all accounts.
- **Captcha Integration**: Protecting registration and verification requests.
- **IP Rate Limiting**: Preventing abuse of the verification system.