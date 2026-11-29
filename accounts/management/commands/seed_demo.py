from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import CustomUser, Department, EmployeeProfile
from courses.models import Course, CourseModule, Lesson
from training.models import Enrollment, LessonProgress
from assessments.models import Assessment, Question, AnswerOption
from competencies.models import Competency, EmployeeCompetency
from knowledge.models import KnowledgeArticle
from notifications.models import Notification


COURSE_SYLLABI = {
    'Python for Business': {
        'description': 'A practical introduction to Python for everyday business analysis. Learn to work with data, automate repetitive tasks, and communicate results with confidence.',
        'objectives': 'Read and write clear Python code.\nClean and summarize business data.\nAutomate a repeatable workflow and validate its output.',
        'prerequisites': 'No programming experience is required. Bring a laptop with Python installed for the optional practice activities.',
        'modules': [
            ('Python Foundations', 'Set up a small Python workspace and use variables, data types, conditions, and loops to express common business rules.', ['Your first business script', 'Values, variables, and decisions', 'Repeatable work with loops']),
            ('Working with Business Data', 'Load structured information, inspect its quality, transform it safely, and summarize the result for a business question.', ['Lists and dictionaries for business records', 'Cleaning and validating input data', 'Summaries that answer a question']),
            ('Automation and Communication', 'Turn a repeatable process into a reliable script and explain what the results do and do not show.', ['Functions for reusable steps', 'Automating a recurring report', 'Review, test, and share your script']),
        ],
    },
    'Communicating with Impact': {
        'description': 'Build clear, confident communication habits for meetings, written updates, and challenging conversations. Practice adapting your message to the audience and the outcome you need.',
        'objectives': 'Structure a message around its purpose and audience.\nListen actively and check understanding.\nGive useful feedback and handle disagreement constructively.',
        'prerequisites': 'No prerequisites. Bring a recent workplace communication scenario to use in the exercises.',
        'modules': [
            ('Purposeful Messages', 'Choose the goal, audience, and key takeaway before selecting a channel or writing a message.', ['Start with the outcome', 'Make complex ideas clear', 'Choose the right channel and tone']),
            ('Listening and Dialogue', 'Use focused listening, clarifying questions, and summaries to understand others before responding.', ['Listen for facts and concerns', 'Ask open and clarifying questions', 'Check understanding without assumptions']),
            ('Feedback and Difficult Conversations', 'Give specific, respectful feedback and prepare for disagreement with shared goals and actionable next steps.', ['Feedback people can act on', 'Prepare for a difficult conversation', 'Agree on next steps and follow-up']),
        ],
    },
    'Leading High-Performance Teams': {
        'description': 'Learn practical ways to build trust, align a team around outcomes, coach performance, and create the conditions for people to do their best work.',
        'objectives': 'Set clear team outcomes and expectations.\nCoach through questions and timely feedback.\nAddress obstacles and strengthen team accountability.',
        'prerequisites': 'Designed for current and aspiring team leads. No formal management experience is required.',
        'modules': [
            ('Build Trust and Clarity', 'Create shared expectations, psychological safety, and clear ownership so team members can contribute effectively.', ['The conditions for team trust', 'Make roles and expectations visible', 'Create a useful team working agreement']),
            ('Coach for Performance', 'Support growth through regular check-ins, active listening, specific feedback, and agreed development actions.', ['Shift from directing to coaching', 'Run a focused one-to-one', 'Turn feedback into a growth plan']),
            ('Deliver Together', 'Keep work aligned, resolve friction early, and learn from outcomes as a team.', ['Set outcomes and review progress', 'Address conflict constructively', 'Run a team retrospective']),
        ],
    },
    'Project Management Essentials': {
        'description': 'Take a project from a clear business need through planning, delivery, risk management, and closeout using approachable, practical project tools.',
        'objectives': 'Define scope, outcomes, and success measures.\nBuild a realistic plan with owners and dependencies.\nTrack risks, communicate changes, and close work responsibly.',
        'prerequisites': 'No project-management certification or prior experience is required.',
        'modules': [
            ('Define the Project', 'Translate a request into an agreed outcome, scope, stakeholders, and measurable definition of success.', ['From business need to project brief', 'Scope, constraints, and assumptions', 'Map stakeholders and success measures']),
            ('Plan the Work', 'Break work into deliverables, estimate effort, identify dependencies, and assign clear ownership.', ['Build a deliverable-based work plan', 'Estimate time and manage dependencies', 'Identify risks before they become issues']),
            ('Deliver and Close', 'Monitor progress, communicate decisions and changes, and capture lessons at project close.', ['Run a simple progress review', 'Manage changes and escalations', 'Close the project and capture learning']),
        ],
    },
    'Digital Workplace Fundamentals': {
        'description': 'Work more confidently in a digital workplace by organizing information, collaborating across tools, protecting data, and building accessible work habits.',
        'objectives': 'Organize and share digital information responsibly.\nCollaborate effectively using common workplace tools.\nApply security, privacy, and accessibility basics.',
        'prerequisites': 'Basic experience using a computer and the internet is helpful.',
        'modules': [
            ('Organize Digital Work', 'Create a dependable approach to files, versions, calendars, and task information that supports team access.', ['Find and organize shared information', 'Manage versions and collaboration', 'Build a practical digital work routine']),
            ('Collaborate Across Tools', 'Select communication and collaboration tools based on the work, audience, and need for a clear record.', ['Choose the right collaboration tool', 'Make meetings and shared work effective', 'Write updates others can act on']),
            ('Work Safely and Accessibly', 'Use safe account habits and inclusive content practices to protect information and improve access.', ['Recognize common digital risks', 'Protect accounts and sensitive data', 'Create accessible digital content']),
        ],
    },
    'Cybersecurity Awareness': {
        'description': 'Recognize common security threats and practice safe decisions when handling email, passwords, devices, sensitive information, and unexpected requests.',
        'objectives': 'Spot suspicious messages and social-engineering signals.\nProtect accounts, devices, and sensitive information.\nReport suspected incidents promptly using the right process.',
        'prerequisites': 'No technical security background is needed.',
        'modules': [
            ('Recognize Threats', 'Identify common phishing, impersonation, and social-engineering patterns and pause before acting on unusual requests.', ['Read the signals in a suspicious message', 'Verify unexpected requests', 'Avoid risky links and attachments']),
            ('Protect Accounts and Data', 'Apply strong authentication, safe device practices, and data-handling choices appropriate to the information.', ['Use passwords and multi-factor authentication safely', 'Secure devices and remote work', 'Handle and share information carefully']),
            ('Respond and Report', 'Contain potential exposure, preserve useful details, and report concerns through organizational channels without delay.', ['What to do when something feels wrong', 'Report a suspected security incident', 'Learn from security scenarios']),
        ],
    },
    'Data Analytics Foundations': {
        'description': 'Build a sound analytics workflow: frame a question, inspect and prepare data, choose a useful summary, and communicate findings without overstating them.',
        'objectives': 'Turn a business question into an analysis plan.\nCheck data quality and select appropriate measures.\nExplain findings, limitations, and next steps clearly.',
        'prerequisites': 'Comfort with basic tables and percentages is useful. No coding is required.',
        'modules': [
            ('Frame the Question', 'Define the decision to support, the population and time period, and the measures that can answer the question.', ['Ask an answerable business question', 'Choose measures that match the question', 'Understand data sources and definitions']),
            ('Prepare and Explore Data', 'Inspect completeness and consistency, address common quality issues, and use summaries to identify patterns.', ['Check data quality before analysis', 'Prepare and segment a dataset', 'Explore distributions and comparisons']),
            ('Explain the Findings', 'Present evidence in a suitable visual, distinguish observation from cause, and identify limitations and follow-up actions.', ['Choose a clear chart for the message', 'Avoid misleading comparisons', 'Present insight, caveats, and next steps']),
        ],
    },
    'Professional Presence': {
        'description': 'Strengthen your professional presence by understanding your strengths, communicating your value, building productive relationships, and creating a focused development plan.',
        'objectives': 'Describe strengths and development goals with evidence.\nBuild a clear professional introduction and profile.\nCreate a practical plan for relationships and continued growth.',
        'prerequisites': 'No prerequisites. Reflection activities work best when grounded in recent work examples.',
        'modules': [
            ('Know Your Strengths', 'Use examples and feedback to identify strengths, values, and areas where focused development can increase impact.', ['Map strengths to meaningful work', 'Use feedback as development evidence', 'Choose a focused growth goal']),
            ('Communicate Your Value', 'Introduce your experience and contribution clearly while adapting detail and tone to the professional context.', ['Build a concise professional introduction', 'Make your work and impact visible', 'Show a credible professional profile']),
            ('Grow Your Network and Plan', 'Build reciprocal working relationships and translate a long-term ambition into small, trackable next steps.', ['Create useful professional connections', 'Ask for support and feedback', 'Write a 30-day development plan']),
        ],
    },
    'Advanced Python Automation': {
        'description': 'Design maintainable Python automation for real workflows. Practice modular structure, reliable input and error handling, testing, and clear operational handover.',
        'objectives': 'Break automation into testable, reusable components.\nHandle invalid input and expected failures safely.\nTest, document, and maintain an automated workflow.',
        'prerequisites': 'Familiarity with Python variables, functions, collections, and basic file operations is recommended.',
        'modules': [
            ('Design Maintainable Automation', 'Translate a manual process into explicit inputs, outputs, steps, and boundaries before writing reusable code.', ['Map the process and define boundaries', 'Structure code into reusable functions', 'Separate configuration from logic']),
            ('Reliability and Error Handling', 'Validate data at boundaries, handle expected failures clearly, and make automation observable and repeatable.', ['Validate inputs and protect assumptions', 'Handle exceptions with useful messages', 'Log decisions and make runs repeatable']),
            ('Test and Operate', 'Use focused tests and a clear handover to ensure the script behaves as expected and can be safely maintained.', ['Test normal and edge cases', 'Review, refactor, and improve quality', 'Document and hand over an automation']),
        ],
    },
    'Strategic Management': {
        'description': 'Connect organizational direction to measurable priorities, thoughtful resource choices, and a practical review rhythm that helps teams adapt as conditions change.',
        'objectives': 'Analyze internal capability and external conditions.\nTranslate strategic choices into measurable priorities.\nReview performance signals and adapt plans responsibly.',
        'prerequisites': 'Best suited to managers and emerging leaders who contribute to team or organizational planning.',
        'modules': [
            ('Understand Strategic Context', 'Assess the environment, organizational capability, stakeholders, and assumptions that shape strategic choices.', ['Read the external environment', 'Assess internal strengths and constraints', 'Surface assumptions and strategic risks']),
            ('Make and Align Choices', 'Select a small number of coherent priorities and align measures, resources, and ownership to those choices.', ['Choose a focused strategic direction', 'Translate choices into objectives', 'Align people, resources, and measures']),
            ('Execute and Adapt', 'Use review conversations and performance evidence to keep execution aligned and adjust when conditions change.', ['Build a strategy execution rhythm', 'Interpret signals and manage trade-offs', 'Adapt plans and communicate decisions']),
        ],
    },
    'Excel for Business Reporting': {
        'description': 'Use spreadsheet tools to organize business data, build reliable formulas, summarize results, and create clear reports that support everyday decisions.',
        'objectives': 'Structure and validate spreadsheet data.\nUse formulas and summaries to answer business questions.\nCreate clear reports and charts with appropriate context.',
        'prerequisites': 'Basic computer skills are helpful. No advanced spreadsheet experience is required.',
        'modules': [
            ('Organize Reliable Data', 'Prepare a well-structured worksheet and check data quality before relying on calculations or reports.', ['Structure a useful business table', 'Sort, filter, and validate data', 'Spot common data quality issues']),
            ('Calculate and Summarize', 'Use formulas and summary tools to calculate consistent measures and answer practical business questions.', ['Build formulas with clear references', 'Use conditional calculations', 'Summarize data with pivot tables']),
            ('Present a Useful Report', 'Choose suitable charts, make key results easy to scan, and document assumptions and limitations.', ['Select a chart for the message', 'Format a readable report', 'Check and share your final workbook']),
        ],
    },
    'Financial Literacy for Teams': {
        'description': 'Build confidence with everyday business finance concepts, including budgets, costs, cash flow, and the financial measures used to assess decisions.',
        'objectives': 'Explain common financial statements and business measures.\nInterpret budgets, costs, and variances.\nUse financial context to support responsible decisions.',
        'prerequisites': 'No finance background is required. Examples use simple arithmetic and familiar workplace scenarios.',
        'modules': [
            ('Understand Business Finance', 'Connect financial statements and common measures to the activities and decisions that shape organizational performance.', ['Read the basics of an income statement', 'Understand assets, liabilities, and cash', 'Connect operational work to financial results']),
            ('Plan and Monitor Budgets', 'Build a practical budget view and investigate differences between planned and actual results.', ['Build a simple budget', 'Understand fixed and variable costs', 'Explain a budget variance']),
            ('Make Informed Decisions', 'Compare options using relevant costs, benefits, assumptions, and risks without overstating financial certainty.', ['Estimate costs and benefits', 'Use break-even thinking', 'Present a financially informed recommendation']),
        ],
    },
    'Customer Service Excellence': {
        'description': 'Deliver consistent, thoughtful customer experiences by understanding needs, communicating clearly, resolving issues, and learning from customer feedback.',
        'objectives': 'Understand customer needs through active listening.\nRespond clearly and resolve concerns constructively.\nUse feedback to improve service quality.',
        'prerequisites': 'No prerequisites. Bring a customer interaction or service scenario to practice with.',
        'modules': [
            ('Understand the Customer', 'Listen for customer goals, constraints, and concerns, then confirm understanding before recommending a next step.', ['Map the customer journey', 'Ask useful discovery questions', 'Adapt communication to the customer']),
            ('Resolve Requests and Issues', 'Take ownership of requests, set clear expectations, and resolve or escalate issues with an appropriate handoff.', ['Set expectations and follow through', 'Respond to a difficult interaction', 'Escalate with clear context']),
            ('Improve the Experience', 'Use service feedback and recurring themes to identify practical improvements and close the loop with customers.', ['Collect and interpret feedback', 'Identify a service improvement', 'Measure results and share learning']),
        ],
    },
    'Inclusive Workplace Essentials': {
        'description': 'Create more inclusive day-to-day working practices by recognizing barriers, communicating respectfully, and making collaboration accessible to everyone.',
        'objectives': 'Recognize common barriers to inclusion and participation.\nUse respectful, inclusive communication.\nMake meetings and shared work more accessible.',
        'prerequisites': 'No prerequisites. Activities focus on practical choices in everyday workplace situations.',
        'modules': [
            ('Recognize Inclusion in Practice', 'Notice how assumptions, team norms, and workplace processes can affect belonging and participation.', ['Understand belonging and inclusion', 'Recognize assumptions and bias', 'Notice barriers in everyday work']),
            ('Communicate with Respect', 'Use thoughtful language, curiosity, and constructive responses to support respectful interactions across differences.', ['Choose respectful, clear language', 'Listen across different perspectives', 'Respond constructively to concerns']),
            ('Make Collaboration Accessible', 'Plan meetings and shared work so that people can participate, access information, and contribute in different ways.', ['Plan inclusive meetings', 'Share accessible information', 'Build inclusive team habits']),
        ],
    },
}

DEMO_ASSESSMENT_QUESTIONS = {
    'Python for Business': [
        ('Which Python structure is best for looking up a value by a customer ID?', 'A dictionary keyed by customer ID', 'A list of unrelated strings', 'A loop counter', 'A single Boolean value'),
        ('Before summarizing sales records, what should a reliable script do first?', 'Validate and clean the input data', 'Delete rows that look unusual without review', 'Assume every value has the expected type', 'Format the report before reading the records'),
        ('How should a recurring business report be made easier to test and reuse?', 'Put repeatable steps in functions and verify the output', 'Copy the same code into a new script each week', 'Hide all calculations in one long expression', 'Skip checks because the input is familiar'),
    ],
    'Communicating with Impact': [
        ('What should guide the structure of a workplace update?', 'Its audience, purpose, and key takeaway', 'The longest details available', 'The writer’s preferred communication channel only', 'A list of every task completed'),
        ('What is an active-listening response when a request is unclear?', 'Ask a clarifying question and summarize what you understood', 'Interrupt with a solution before hearing the concern', 'Change the subject to a similar experience', 'Assume the request matches a previous one'),
        ('Which feedback is most useful to a colleague?', 'Describe a specific behavior, its impact, and a next step', 'Label the person without giving an example', 'Wait until the annual review to mention it', 'Compare them with another colleague'),
    ],
    'Leading High-Performance Teams': [
        ('What helps a team coordinate work with fewer misunderstandings?', 'Shared expectations, clear ownership, and working agreements', 'Keeping responsibilities informal and unstated', 'Changing priorities without explaining why', 'Avoiding discussion of team norms'),
        ('How can a manager coach an employee through a performance challenge?', 'Ask focused questions and agree on a practical next action', 'Take over the work without discussing the goal', 'Give general criticism with no follow-up', 'Wait for the next formal review'),
        ('What is the purpose of a team retrospective?', 'Identify learning and agree on improvements for future work', 'Assign blame for every missed target', 'Replace project planning with an informal discussion', 'Review individual performance rankings only'),
    ],
    'Project Management Essentials': [
        ('What should a project brief clarify before detailed planning begins?', 'The outcome, scope, stakeholders, and success measures', 'Only the project name and launch date', 'Every implementation detail before stakeholder input', 'A solution without the business need'),
        ('How should a project plan handle dependent tasks?', 'Show their sequence, owners, and impact on delivery dates', 'Schedule them independently with no links', 'Assign all tasks to the project manager', 'Remove milestones to avoid changing them'),
        ('A stakeholder requests new work after delivery has started. What is the best next step?', 'Assess the effect on scope, time, and resources before agreeing', 'Add it immediately without recording the change', 'Reject every request automatically', 'Remove an existing deliverable without discussion'),
    ],
    'Digital Workplace Fundamentals': [
        ('How can a team reduce confusion when editing shared documents?', 'Use an agreed shared location and its version history', 'Save separate files with ambiguous names', 'Send every revision as a new email attachment', 'Let each person maintain an unrelated copy'),
        ('What should determine which collaboration tool a team uses?', 'The task, audience, access needs, and record required', 'Which tool has the most features', 'The personal preference of the first participant', 'Whether the tool avoids keeping any record'),
        ('What is a responsible way to share sensitive workplace information?', 'Use an approved service and grant only necessary access', 'Post it in a public channel for convenience', 'Send it to a personal account', 'Reuse a public link with no access controls'),
    ],
    'Cybersecurity Awareness': [
        ('An email urgently asks you to sign in through an unfamiliar link. What should you do?', 'Verify the request through a trusted channel and report it if suspicious', 'Open the link because the message sounds urgent', 'Reply with your password to confirm your identity', 'Forward it to coworkers to see what they think'),
        ('What does multi-factor authentication add to account security?', 'A second proof of identity beyond the password', 'A guarantee that phishing messages cannot arrive', 'A way to share one password across a team', 'An automatic backup of every device'),
        ('You may have opened a suspicious attachment. What is the best response?', 'Report it promptly using the organization’s incident process', 'Delete the message and assume nothing happened', 'Wait to see if coworkers report the same issue', 'Disable security tools to avoid alerts'),
    ],
    'Data Analytics Foundations': [
        ('What makes a business question suitable for analysis?', 'It defines a decision, population, time period, and useful measure', 'It asks for every available metric at once', 'It assumes the desired result in advance', 'It avoids defining which records are included'),
        ('What should you check before calculating a summary from a dataset?', 'Missing values, duplicates, and inconsistent definitions', 'Whether the chart colors match the company logo', 'Only the number of columns', 'Whether the average confirms expectations'),
        ('A sales measure and an advertising measure rise together. What can you conclude?', 'They are associated, but this alone does not prove one caused the other', 'Advertising definitely caused every sales increase', 'The measures are unrelated by definition', 'The dataset needs no further investigation'),
    ],
    'Professional Presence': [
        ('How can you describe a professional strength credibly?', 'Connect it to a specific example and its impact', 'Use a broad claim with no supporting example', 'List only personal preferences', 'Avoid describing outcomes'),
        ('What makes a concise professional introduction effective?', 'It explains your role, contribution, and relevant value to the listener', 'It recites every job responsibility in detail', 'It focuses only on future aspirations', 'It uses jargon regardless of the audience'),
        ('What should a practical development plan include?', 'A focused goal, next actions, and a way to review progress', 'A distant ambition with no next step', 'A list of unrelated courses', 'A promise to improve without a timeframe'),
    ],
    'Advanced Python Automation': [
        ('Where should an automation validate data received from an external file?', 'At the input boundary before relying on its values', 'Only after the report has been sent', 'Nowhere if the file name is familiar', 'Inside an unrelated formatting function'),
        ('How should an automation handle an expected file-reading failure?', 'Handle the specific failure and report useful context', 'Suppress every exception and claim success', 'Retry forever without recording the issue', 'Return unrelated default data silently'),
        ('Which tests best support a reliable automation handover?', 'Normal cases, edge cases, and expected failure cases', 'One test using only ideal sample data', 'A visual check of the source code', 'No tests if the script ran once'),
    ],
    'Strategic Management': [
        ('What should inform a strategic choice?', 'External conditions, internal capability, stakeholders, and assumptions', 'A single short-term metric in isolation', 'A competitor’s plan without local context', 'A priority list with no evidence'),
        ('How can leaders turn a strategic choice into execution?', 'Align objectives, measures, resources, and ownership', 'Announce a goal without assigning responsibility', 'Track activity without connecting it to outcomes', 'Fund every initiative equally'),
        ('A review shows that a key assumption has changed. What should leaders do?', 'Reassess the plan and adapt priorities based on the new evidence', 'Ignore the evidence to preserve the original plan', 'Stop measuring performance', 'Change goals without explaining the reason'),
    ],
    'Excel for Business Reporting': [
        ('How should source data be arranged for reliable spreadsheet analysis?', 'A consistent table with one header row and one record per row', 'Merged cells throughout the data range', 'Several unrelated tables in the same columns', 'Totals inserted between individual records'),
        ('What is a pivot table useful for?', 'Summarizing and comparing records by selected categories', 'Replacing validation of the source data', 'Guaranteeing that formulas contain no errors', 'Storing confidential information more securely'),
        ('What should guide your choice of chart in a business report?', 'The comparison or pattern the reader needs to understand', 'The number of colors available', 'The chart type used in the previous report', 'How much decoration can fit on the page'),
    ],
    'Financial Literacy for Teams': [
        ('What does an income statement primarily summarize?', 'Revenue, expenses, and profit or loss over a period', 'Only the cash currently in a bank account', 'Every asset and liability on one date', 'Employee attendance by department'),
        ('Actual spending is above budget. What is a useful first step?', 'Investigate the size and cause of the variance', 'Change the budget total to match actual spending', 'Assume every overspend is avoidable', 'Stop recording expenses for the period'),
        ('Which cost usually changes as the volume of activity changes?', 'A variable cost', 'A fixed cost that remains constant within its relevant range', 'A sunk cost from a past decision', 'A budget target'),
    ],
    'Customer Service Excellence': [
        ('A customer describes a problem but the desired outcome is unclear. What should you do?', 'Ask focused questions and confirm the customer’s need', 'Offer the first available solution without checking', 'Transfer the customer without context', 'Repeat the policy without listening'),
        ('How should you handle a request that cannot be resolved immediately?', 'Set a clear expectation, take ownership, and follow up', 'Promise a result you cannot guarantee', 'Leave the customer to contact another team', 'Close the request without an update'),
        ('How can customer feedback improve service?', 'Look for recurring themes and test practical improvements', 'Treat one comment as proof of every customer’s view', 'Ignore feedback that is not positive', 'Collect feedback but never review it'),
    ],
    'Inclusive Workplace Essentials': [
        ('A team member is repeatedly left out of discussions. What is a useful first response?', 'Notice the barrier and make space for their participation', 'Assume they do not want to contribute', 'Ask others to speak for them', 'Avoid changing the meeting format'),
        ('What supports respectful communication across different perspectives?', 'Use clear language, listen with curiosity, and avoid assumptions', 'Rely on stereotypes to predict someone’s view', 'Treat disagreement as a personal failure', 'Use unexplained jargon to save time'),
        ('How can a meeting be more accessible to participants?', 'Share materials in advance and provide accessible ways to contribute', 'Use one participation method for every activity', 'Share decisions only with people who attended', 'Avoid captions and written notes'),
    ],
}


def populate_course_syllabus(course, syllabus):
    course.description = syllabus['description']
    course.learning_objectives = syllabus['objectives']
    course.prerequisites = syllabus['prerequisites']
    course.save(update_fields=['description', 'learning_objectives', 'prerequisites'])
    activity_prompts = [
        'Write down the key inputs, decisions, and people involved before you begin.',
        'Use a recent workplace example to practice the method and note what changed.',
        'Create a short checklist and define one signal that would show the approach worked.',
    ]
    for module_order, (module_title, objective, lesson_titles) in enumerate(syllabus['modules'], start=1):
        module, _ = CourseModule.objects.get_or_create(
            course=course,
            order=module_order,
            defaults={'title': module_title, 'learning_objective': objective},
        )
        module.title = module_title
        module.learning_objective = objective
        module.save(update_fields=['title', 'learning_objective'])

        for lesson_order, lesson_title in enumerate(lesson_titles, start=1):
            lesson, _ = Lesson.objects.get_or_create(
                module=module,
                order=lesson_order,
                defaults={'title': lesson_title},
            )
            lesson.title = lesson_title
            lesson.content = (
                f'Lesson focus: {lesson_title}.\n\n'
                f'In this part of {course.title}, you will work on {objective.lower()}\n\n'
                f'Practice: {activity_prompts[lesson_order - 1]}\n\n'
                'Reflection: What is one action you can apply in your role this week? '
                'Note the result and one question you would like to explore further.'
            )
            lesson.save(update_fields=['title', 'content'])


def populate_default_assessment(course):
    question_data = DEMO_ASSESSMENT_QUESTIONS[course.title]
    title = f'{course.title} Knowledge Check'
    assessment = course.assessments.filter(title=title).first()
    if assessment is None:
        if course.assessments.exists():
            return
        assessment = Assessment.objects.create(
            course=course,
            title=title,
            pass_percentage=70,
        )
    else:
        existing_questions = list(
            assessment.questions.prefetch_related('options').order_by('order', 'pk')
        )
        placeholder_option_texts = {
            'Apply learning through practical action',
            'Ignore workplace context',
            'Delay implementation',
        }
        is_seed_placeholder = len(existing_questions) == 3 and all(
            question.order == order
            and question.marks == 1
            and question.text.startswith('Which statement best describes a key principle in ')
            and {option.text for option in question.options.all()} == placeholder_option_texts
            and {
                option.text for option in question.options.all() if option.is_correct
            } == {'Apply learning through practical action'}
            for order, question in enumerate(existing_questions, start=1)
        )
        if not is_seed_placeholder:
            return
        assessment.questions.all().delete()

    for order, (text, correct_answer, *incorrect_answers) in enumerate(question_data, start=1):
        question = Question.objects.create(
            assessment=assessment,
            text=text,
            marks=1,
            order=order,
        )
        AnswerOption.objects.create(
            question=question,
            text=correct_answer,
            is_correct=True,
        )
        for answer in incorrect_answers:
            AnswerOption.objects.create(question=question, text=answer)


class Command(BaseCommand):
    help = 'Populate Capacity Connect with realistic demo data'

    def handle(self, *args, **options):
        admin, _ = CustomUser.objects.get_or_create(username='admin', defaults={'role':'ADMIN','full_name':'Alex Morgan','email':'admin@capacity.local','is_staff':True,'is_superuser':True})
        if not admin.check_password('Admin@123'):
            admin.set_password('Admin@123'); admin.save()

        departments = [Department.objects.get_or_create(name=name)[0] for name in ['Technology','Operations','Human Resources','Finance','Customer Success']]
        trainers = []
        for i, name in enumerate(['Jordan Lee','Priya Shah','Marcus Reed'],1):
            trainer, _ = CustomUser.objects.get_or_create(username=f'trainer{i}', defaults={'role':'TRAINER','full_name':name,'email':f'trainer{i}@capacity.local','department':departments[i-1],'designation':'Learning Specialist'})
            trainer.set_password('Trainer@123'); trainer.save()
            trainers.append(trainer)

        employees = []
        names = ['Aisha Bello','David Chen','Maya Iyer','Noah Wilson','Sara Ahmed','Leo Martins','Zoe Taylor','Omar Haddad','Emma Brown','Ravi Nair','Grace Kim','Sam Jones','Lina Costa','Ethan Davis','Nora Patel']
        for i, name in enumerate(names,1):
            employee, _ = CustomUser.objects.get_or_create(username=f'employee{i}', defaults={'role':'EMPLOYEE','full_name':name,'email':f'employee{i}@capacity.local','department':departments[(i-1)%5],'designation':['Analyst','Coordinator','Specialist','Associate','Manager'][i%5]})
            employee.set_password('Employee@123'); employee.save()
            EmployeeProfile.objects.get_or_create(user=employee, defaults={'employee_id':f'CC-{i:04d}'})
            employees.append(employee)

        course_data = [
            ('Python for Business','Technical Skills','Beginner',8),
            ('Communicating with Impact','Communication Skills','Beginner',6),
            ('Leading High-Performance Teams','Leadership','Intermediate',10),
            ('Project Management Essentials','Management','Intermediate',12),
            ('Digital Workplace Fundamentals','Digital Skills','Beginner',5),
            ('Cybersecurity Awareness','Cybersecurity','Beginner',4),
            ('Data Analytics Foundations','Data Analytics','Intermediate',9),
            ('Professional Presence','Professional Development','Beginner',3),
            ('Advanced Python Automation','Technical Skills','Advanced',14),
            ('Strategic Management','Management','Advanced',16),
            ('Excel for Business Reporting','Data Analytics','Beginner',6),
            ('Financial Literacy for Teams','Finance','Beginner',5),
            ('Customer Service Excellence','Customer Success','Intermediate',7),
            ('Inclusive Workplace Essentials','Professional Development','Beginner',4),
        ]
        courses = []
        for i, (title,category,level,hours) in enumerate(course_data):
            course, _ = Course.objects.get_or_create(title=title, defaults={'description':f'Practical, role-ready learning in {title.lower()}.','category':category,'trainer':trainers[i%3],'difficulty':level,'duration_hours':hours,'learning_objectives':f'Understand core concepts and apply {category.lower()} in daily work.','status':'PUBLISHED'})
            courses.append(course)
            course.category = category
            course.trainer = trainers[i%3]
            course.difficulty = level
            course.duration_hours = hours
            course.status = 'PUBLISHED'
            course.save(update_fields=['category', 'trainer', 'difficulty', 'duration_hours', 'status'])
            populate_course_syllabus(course, COURSE_SYLLABI[title])
            populate_default_assessment(course)

        for i, employee in enumerate(employees):
            for course in courses[:5]:
                if (i + courses.index(course)) % 3:
                    enrollment, _ = Enrollment.objects.get_or_create(employee=employee,course=course)
                    lessons = Lesson.objects.filter(module__course=course)
                    for lesson in lessons[:(i%3)]:
                        LessonProgress.objects.get_or_create(enrollment=enrollment,lesson=lesson,defaults={'completed':True,'completed_at':timezone.now()})
                    completed = LessonProgress.objects.filter(enrollment=enrollment,completed=True).count()
                    enrollment.progress = round(completed/max(lessons.count(),1)*100)
                    if completed >= lessons.count() and lessons.exists():
                        enrollment.status='COMPLETED'; enrollment.completion_date=timezone.now()
                    elif completed:
                        enrollment.status='IN_PROGRESS'
                        enrollment.completion_date=None
                    else:
                        enrollment.status='ENROLLED'
                        enrollment.completion_date=None
                    enrollment.save()

        competency_names = [('Communication','Soft Skills'),('Problem Solving','Professional Skills'),('Technical Knowledge','Technical Skills'),('Leadership','Management'),('Teamwork','Soft Skills'),('Time Management','Professional Skills'),('Digital Literacy','Digital Skills'),('Critical Thinking','Professional Skills')]
        competencies = [Competency.objects.get_or_create(name=name,defaults={'skill_category':category,'description':f'Measures practical {name.lower()} capability.'})[0] for name,category in competency_names]
        for i, employee in enumerate(employees):
            for j, competency in enumerate(competencies):
                EmployeeCompetency.objects.update_or_create(employee=employee,competency=competency,defaults={'rating':((i+j)%5)+1,'target_rating':4,'evaluator':trainers[j%3]})

        article_data = [
            ('Effective Remote Collaboration','Technical Documentation','Guidance for clear asynchronous communication and team alignment.'),
            ('Annual Leave Policy','Company Policies','A concise guide to leave requests and approval workflows.'),
            ('Learning with the 70-20-10 Model','Learning Resources','How experience, coaching and formal learning combine to build capability.'),
            ('Python Debugging Tutorial','Tutorials','A practical workflow for finding and resolving code issues.'),
            ('Security Best Practices','Best Practices','Protect organizational information across devices and systems.'),
        ]
        for title,category,summary in article_data:
            KnowledgeArticle.objects.get_or_create(title=title,defaults={'summary':summary,'content':summary+'\\n\\nUse this resource as part of your personal development plan.','category':category,'author':admin})
        for employee in employees[:5]:
            Notification.objects.get_or_create(recipient=employee,title='Welcome to Capacity Connect',defaults={'message':'Explore published courses and start building your skills.'})

        self.stdout.write(self.style.SUCCESS('Demo data seeded successfully.'))
