const API_BASE = "/api/students";

const els = {
  tableBody: document.getElementById("studentTableBody"),
  emptyState: document.getElementById("emptyState"),
  totalCount: document.getElementById("totalCount"),
  courseList: document.getElementById("courseList"),
  form: document.getElementById("studentForm"),
  formTitle: document.getElementById("formTitle"),
  formError: document.getElementById("formError"),
  submitBtn: document.getElementById("submitBtn"),
  cancelEditBtn: document.getElementById("cancelEditBtn"),
  studentId: document.getElementById("studentId"),
  fullName: document.getElementById("fullName"),
  email: document.getElementById("email"),
  phone: document.getElementById("phone"),
  course: document.getElementById("course"),
  searchInput: document.getElementById("searchInput"),
};

let editingId = null;

async function loadStudents(query = "") {
  try {
    const url = query
      ? `${API_BASE}/search?q=${encodeURIComponent(query)}`
      : API_BASE;
    const res = await fetch(url);
    const payload = await res.json();

    if (!res.ok || !payload.success) {
      throw new Error(payload.error || "Failed to load students");
    }
    renderTable(payload.data);
    renderStats(payload.data, query);
  } catch (err) {
    console.error(err);
    els.tableBody.innerHTML = "";
    els.emptyState.style.display = "block";
    els.emptyState.textContent = "Could not load students. Is the backend running?";
  }
}

function renderTable(students) {
  els.tableBody.innerHTML = "";

  if (!students || students.length === 0) {
    els.emptyState.style.display = "block";
    els.emptyState.textContent = "No students found.";
    return;
  }
  els.emptyState.style.display = "none";

  students.forEach((s) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td data-label="Name">${escapeHtml(s.full_name)}</td>
      <td data-label="Email">${escapeHtml(s.email)}</td>
      <td data-label="Phone">${escapeHtml(s.phone)}</td>
      <td data-label="Course">${escapeHtml(s.course)}</td>
      <td data-label="Enrolled On">${escapeHtml(s.enrolled_on)}</td>
      <td data-label="Actions">
        <button class="action-btn edit-btn" data-id="${s.id}">Edit</button>
        <button class="action-btn delete-btn" data-id="${s.id}">Delete</button>
      </td>
    `;
    els.tableBody.appendChild(tr);

    tr.querySelector(".edit-btn").addEventListener("click", () => startEdit(s));
    tr.querySelector(".delete-btn").addEventListener("click", () => handleDelete(s.id, s.full_name));
  });
}

function renderStats(students, query) {
  els.totalCount.textContent = students.length;

  const counts = {};
  students.forEach((s) => {
    counts[s.course] = (counts[s.course] || 0) + 1;
  });

  els.courseList.innerHTML = "";
  Object.entries(counts).forEach(([course, count]) => {
    const pill = document.createElement("span");
    pill.className = "course-pill";
    pill.textContent = `${course}: ${count}`;
    els.courseList.appendChild(pill);
  });

  if (query) {
    els.totalCount.parentElement.querySelector(".stat-label").textContent =
      "Matching Students";
  } else {
    els.totalCount.parentElement.querySelector(".stat-label").textContent =
      "Total Students";
  }
}

function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

els.form.addEventListener("submit", async (e) => {
  e.preventDefault();
  els.formError.textContent = "";

  const payload = {
    full_name: els.fullName.value.trim(),
    email: els.email.value.trim(),
    phone: els.phone.value.trim(),
    course: els.course.value.trim(),
  };

  // Basic client-side validation (backend re-validates regardless)
  if (!payload.full_name || !payload.email || !payload.phone || !payload.course) {
    els.formError.textContent = "All fields are required.";
    return;
  }
  const emailOk = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(payload.email);
  if (!emailOk) {
    els.formError.textContent = "Please enter a valid email.";
    return;
  }

  try {
    let res, data;
    if (editingId) {
      res = await fetch(`${API_BASE}/${editingId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    } else {
      res = await fetch(API_BASE, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    }
    data = await res.json();

    if (!res.ok || !data.success) {
      throw new Error(data.error || "Something went wrong");
    }

    resetForm();
    await loadStudents(els.searchInput.value.trim());
  } catch (err) {
    els.formError.textContent = err.message;
  }
});

function startEdit(student) {
  editingId = student.id;
  els.studentId.value = student.id;
  els.fullName.value = student.full_name;
  els.email.value = student.email;
  els.phone.value = student.phone;
  els.course.value = student.course;

  els.formTitle.textContent = `Edit Student — ${student.full_name}`;
  els.submitBtn.textContent = "Save Changes";
  els.cancelEditBtn.style.display = "inline-block";
  els.formError.textContent = "";
  els.fullName.focus();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

els.cancelEditBtn.addEventListener("click", resetForm);

function resetForm() {
  editingId = null;
  els.form.reset();
  els.studentId.value = "";
  els.formTitle.textContent = "Add Student";
  els.submitBtn.textContent = "Add Student";
  els.cancelEditBtn.style.display = "none";
  els.formError.textContent = "";
}

async function handleDelete(id, name) {
  const confirmed = window.confirm(`Delete student "${name}"? This cannot be undone.`);
  if (!confirmed) return;

  try {
    const res = await fetch(`${API_BASE}/${id}`, { method: "DELETE" });
    const data = await res.json();
    if (!res.ok || !data.success) {
      throw new Error(data.error || "Failed to delete student");
    }
    if (editingId === id) resetForm();
    await loadStudents(els.searchInput.value.trim());
  } catch (err) {
    alert(err.message);
  }
}

let searchTimer = null;
els.searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  const query = els.searchInput.value.trim();
  searchTimer = setTimeout(() => loadStudents(query), 300);
});

loadStudents();
