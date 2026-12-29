//javascript
// Load issues when page opens
//http://127.0.0.1:8000/static/index.html
async function loadIssues() {
    const list = document.getElementById("issuesList");
    list.innerHTML = "Loading...";

    const res = await fetch("http://127.0.0.1:8000/issues");
    const issues = await res.json();

    list.innerHTML = "";

    issues.forEach(issue => {
        const item = document.createElement("li");
        item.textContent = `${issue.title} - ${issue.location}`;
        list.appendChild(item);
    });
}

// Submit new issue
document.getElementById("issueForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const title = document.getElementById("title").value;
    const location = document.getElementById("location").value;
    const description = document.getElementById("description").value;

    await fetch("http://127.0.0.1:8000/issues", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            reference_number: "WEB-" + Date.now(),
            title,
            location,
            description,
            user_id: 1
        })
    });

    loadIssues();
});

// initial load
loadIssues();