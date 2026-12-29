"use strict";

const projectGrid = document.getElementById("project-grid");
const moreProjects = document.getElementById("more-projects");
const latestUpdate = document.getElementById("latest-update");

function repositoryUrl(project) {
  if (!/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(project.fullName || "")) {
    return "";
  }
  return `https://github.com/${project.fullName}`;
}

function previewUrl(project) {
  const url = project.imageUrl;
  const repo = repositoryUrl(project);
  if (!url || !repo) return "";

  try {
    const parsed = new URL(url);
    if (
      parsed.protocol === "https:" &&
      parsed.hostname === "raw.githubusercontent.com" &&
      parsed.pathname.startsWith(`/${project.fullName}/`)
    ) {
      return parsed.href;
    }
  } catch {
    return "";
  }
  return "";
}

function makePipelinePreview() {
  const art = document.createElement("span");
  art.className = "pipeline-art";
  art.setAttribute("aria-hidden", "true");
  [
    ["DIMENSIONS", "Customer · Product"],
    ["FACTS", "Full · Incremental"],
    ["SQL", "Enriched view"],
  ].forEach(([title, detail], index) => {
    if (index) {
      const arrow = document.createElement("span");
      arrow.className = "pipeline-arrow";
      arrow.textContent = "→";
      art.append(arrow);
    }
    const step = document.createElement("span");
    step.className = "pipeline-step";
    const heading = document.createElement("strong");
    heading.textContent = title;
    const caption = document.createElement("span");
    caption.textContent = detail;
    step.append(heading, caption);
    art.append(step);
  });
  return art;
}

function makePlaceholder() {
  const placeholder = document.createElement("span");
  placeholder.className = "project-placeholder";
  placeholder.textContent = "Project preview";
  placeholder.setAttribute("aria-hidden", "true");
  return placeholder;
}

function makeProjectCard(project) {
  const href = repositoryUrl(project);
  if (!href) throw new Error(`Invalid repository name for ${project.name || "project"}`);

  const article = document.createElement("article");
  article.className = "project";

  const preview = document.createElement("a");
  preview.className = "project-image";
  preview.href = href;
  preview.target = "_blank";
  preview.rel = "noreferrer";
  preview.setAttribute("aria-label", `Open ${project.name} on GitHub`);

  const imageHref = previewUrl(project);
  if (imageHref) {
    const image = document.createElement("img");
    image.src = imageHref;
    image.alt = project.previewAlt || `${project.name} dashboard preview`;
    image.loading = "lazy";
    image.addEventListener("error", () => preview.replaceChildren(makePlaceholder()), { once: true });
    preview.append(image);
  } else if (project.visual === "pipeline") {
    preview.append(makePipelinePreview());
  } else {
    preview.append(makePlaceholder());
  }
  article.append(preview);

  const body = document.createElement("div");
  body.className = "project-body";
  const top = document.createElement("div");
  top.className = "project-top";
  const title = document.createElement("h3");
  title.textContent = project.name;
  const category = document.createElement("span");
  category.className = "section-kicker project-category";
  const order = Number.isInteger(project.order) && project.order > 0
    ? String(project.order).padStart(2, "0")
    : "";
  category.textContent = order ? `${order} / ${project.category}` : project.category;
  top.append(title, category);

  const description = document.createElement("p");
  description.textContent = project.description;
  const projectLink = document.createElement("a");
  projectLink.className = "project-link";
  projectLink.href = href;
  projectLink.target = "_blank";
  projectLink.rel = "noreferrer";
  projectLink.textContent = "Explore project ↗";
  body.append(top, description, projectLink);

  const labels = [...new Set([...(project.technologies || []), ...(project.topics || [])])]
    .filter((label) => typeof label === "string" && label.trim())
    .slice(0, 8);
  if (labels.length) {
    const tags = document.createElement("div");
    tags.className = "tags";
    tags.setAttribute("aria-label", "Technologies and repository topics");
    labels.forEach((label) => {
      const tag = document.createElement("span");
      tag.className = "tag";
      tag.textContent = label;
      tags.append(tag);
    });
    body.append(tags);
  }

  if (typeof project.homepage === "string" && project.homepage.trim()) {
    try {
      const homepage = new URL(project.homepage);
      if (homepage.protocol === "https:") {
        const demoLink = document.createElement("a");
        demoLink.className = "project-link project-demo-link";
        demoLink.href = homepage.href;
        demoLink.target = "_blank";
        demoLink.rel = "noreferrer";
        demoLink.textContent = "Live demo ↗";
        body.append(demoLink);
      }
    } catch {
      // Ignore malformed homepage metadata; the repository link remains available.
    }
  }

  article.append(body);
  return article;
}

function makeMoreCard(project) {
  const href = repositoryUrl(project);
  if (!href) throw new Error(`Invalid repository name for ${project.name || "project"}`);
  const link = document.createElement("a");
  link.className = "more-card";
  link.href = href;
  link.target = "_blank";
  link.rel = "noreferrer";
  const title = document.createElement("strong");
  title.textContent = `${project.name} ↗`;
  const description = document.createElement("span");
  description.textContent = project.description;
  link.append(title, description);
  return link;
}

function isProject(project) {
  return Boolean(
    project &&
    typeof project.name === "string" &&
    typeof project.fullName === "string" &&
    typeof project.description === "string" &&
    typeof project.category === "string" &&
    typeof project.homepage === "string" &&
    typeof project.featured === "boolean" &&
    typeof project.updatedAt === "string" &&
    Number.isInteger(project.order) &&
    Array.isArray(project.topics) &&
    project.topics.every((topic) => typeof topic === "string") &&
    Array.isArray(project.technologies) &&
    project.technologies.every((technology) => typeof technology === "string")
  );
}

function showLoadError() {
  projectGrid.replaceChildren();
  const status = document.createElement("p");
  status.className = "project-status";
  status.setAttribute("role", "status");
  status.textContent = "Project details could not be loaded. Browse all repositories on GitHub.";
  projectGrid.append(status);
  projectGrid.setAttribute("aria-busy", "false");
}

async function loadProjects() {
  if (!projectGrid || !moreProjects) return;
  try {
    const response = await fetch("projects.json", { cache: "no-cache" });
    if (!response.ok) throw new Error(`Project data returned HTTP ${response.status}`);
    const data = await response.json();
    if (
      data.schemaVersion !== 1 ||
      !Array.isArray(data.projects) ||
      data.projects.some((project) => !isProject(project))
    ) {
      throw new Error("Project data has an unsupported format");
    }

    const featured = data.projects
      .filter((project) => project.featured)
      .sort((left, right) => left.order - right.order);
    const additional = data.projects
      .filter((project) => !project.featured)
      .sort((left, right) => left.order - right.order);
    if (!featured.length) throw new Error("No featured projects are available");

    projectGrid.replaceChildren(...featured.map(makeProjectCard));
    moreProjects.replaceChildren(...additional.map(makeMoreCard), ...moreProjects.querySelectorAll(".all-repositories"));
    const latest = data.projects
      .sort((left, right) => Date.parse(right.updatedAt) - Date.parse(left.updatedAt))[0];
    if (latestUpdate && latest) {
      const href = repositoryUrl(latest);
      if (href) {
        latestUpdate.href = href;
        latestUpdate.target = "_blank";
        latestUpdate.rel = "noreferrer";
        latestUpdate.replaceChildren(
          document.createTextNode(`Latest update: ${latest.name} `),
          Object.assign(document.createElement("span"), { textContent: "↗", ariaHidden: "true" })
        );
        latestUpdate.hidden = false;
      }
    }
    projectGrid.setAttribute("aria-busy", "false");
  } catch (error) {
    console.error("Could not load portfolio projects:", error);
    showLoadError();
  }
}

const year = document.getElementById("year");
if (year) year.textContent = String(new Date().getFullYear());

loadProjects();
