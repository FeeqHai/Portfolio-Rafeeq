import inspection from "../assets/iptroDashboard.webp";
import inspectionLogin from "../assets/Ipetro.webp";
import food from "../assets/HomePageWad.webp";
import foodLogin from "../assets/shots/food-login.webp";
import ideas from "../assets/ideasWeli.webp";
import ideasAbout from "../assets/ideasWeliAbout.webp";
import masakModels from "../assets/shots/masak-models.webp";
import masakTechniques from "../assets/shots/masak-techniques.webp";
import masakBatch from "../assets/shots/masak-batch.webp";
import srsAdmin from "../assets/shots/srs-admin.webp";
import srsDashboard from "../assets/shots/srs-dashboard.webp";
import srsPatrol from "../assets/shots/srs-patrol.webp";
import srsEquipment from "../assets/shots/srs-equipment.webp";

export const projects = [
  { id: "inspection", title: "Inspection Report System", year: "2026", category: "Web application",
    images: [[inspection, "Dashboard"], [inspectionLogin, "Sign in"]],
    summary: "Inspection planning and role-based reporting.",
    description: "A web application for inspection planning, equipment records, photo uploads and report generation, with Inspector, Supervisor and Admin workflows.",
    contribution: "Contributed to the application using React, Firebase and Mantine UI, supporting the different roles involved in preparing and reviewing inspection reports.",
    technologies: ["React", "Firebase", "Mantine UI"] },
  { id: "masakgram", title: "MasakGramPrompt", year: "Group project", category: "AI nutrition dashboard",
    images: [[masakModels, "Model selection"], [masakTechniques, "Prompt techniques"], [masakBatch, "Batch experiment"]],
    note: "Screens from a fresh local run, before any experiments.",
    summary: "Nutrition analysis from Malay-English cooking videos.",
    description: "A dashboard that uses locally hosted language models to estimate nutrition from Malay-English cooking transcripts. It compares five models and four prompting techniques across 50 transcripts, with reference-based evaluation and CSV and Excel exports.",
    contribution: "Contributed to the nutrition-analysis dashboard as part of a university group project, using Java, Spring Boot, MySQL and Ollama.",
    technologies: ["Java", "Spring Boot", "MySQL", "Ollama"], link: "https://github.com/FeeqHai/masakgramprompt_group18", linkLabel: "View code" },
  { id: "ideas", title: "IDEAS", year: "2024", category: "E-business training website",
    images: [[ideas, "Home page"], [ideasAbout, "About page"]],
    summary: "E-business training for ASEAN women entrepreneurs.",
    description: "An entrepreneurship training website presenting information and resources for ASEAN women entrepreneurs, developed during my internship at Universiti Malaysia Kelantan.",
    contribution: "Developed the original website using WordPress and Elementor for a side project led by UMK’s FSDK dean.",
    technologies: ["WordPress", "Elementor", "PHP"], link: "https://ideasweli.com/" },
  { id: "srs-patrol", title: "SRS Digital Patrol System", year: "2026", category: "Final year project",
    images: [[srsDashboard, "Patroller dashboard"], [srsPatrol, "Active patrol"], [srsAdmin, "Chairman overview"], [srsEquipment, "Equipment inventory"]],
    note: "Screens from a local run with made-up demo data.",
    summary: "Paper patrol logbooks, replaced by a mobile app.",
    description: "A patrol management app for Malaysia’s volunteer neighbourhood patrols (Skim Rondaan Sukarela). It covers QR attendance with location checks, equipment tracking, incident reports with photos, SOS alerts and the monthly summary report.",
    contribution: "Designing and building the Flutter client, PHP REST API and MySQL database on my own as my UTeM final year project, with separate workflows for chairmen, squad leaders and patrollers.",
    technologies: ["Flutter", "Dart", "PHP", "MySQL"], link: "https://github.com/FeeqHai/srs-patrol-app", linkLabel: "View code" },
  { id: "food", title: "Food Ordering System", year: "Diploma project", category: "Healthcare application",
    images: [[food, "Ward dashboard"], [foodLogin, "Sign in"]],
    summary: "Patient meal management for Hospital Besut.",
    description: "A web-based food ordering system for Hospital Besut’s Dietetics Unit, replacing paper-based filing to support patient meal management for nurses and dietitians.",
    contribution: "Developed a web-based workflow for recording and managing patient meal orders, using PHP and SQL with a Bootstrap interface.",
    technologies: ["PHP", "Bootstrap", "SQL", "XAMPP"] },
];
export const experiences = [
  { id: "freelance", date: "2026", title: "Freelance Project Work", organisation: "Business applications", text: "Power Apps and SharePoint service-order workflows.", detail: "Investigated planner selection, form submission and record binding. Worked with a client on requester, planner and mechanical engineer workflows, and scoped spa booking and e-commerce improvements.", tags: ["Power Apps", "SharePoint"] },
  { id: "internship", date: "JAN — JUN 2024", title: "Web Development Intern", organisation: "Universiti Malaysia Kelantan", text: "IDEAS e-business training website.", detail: "Developed the original IDEAS website and created pages presenting training information and resources for ASEAN women entrepreneurs. Internship: 29 January–14 June 2024.", tags: ["WordPress", "Elementor"] },
];
export const social = { email: "oxbbn123@gmail.com", github: "https://github.com/FeeqHai", linkedin: "https://www.linkedin.com/in/rafeeq-haiqal" };
