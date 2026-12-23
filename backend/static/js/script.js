/* ===============================
   SMARTCAMPUS DASHBOARD SCRIPT
================================ */


/* -------------------------------
   1. STAT NUMBER COUNT ANIMATION
-------------------------------- */

function animateCounters() {
    const counters = document.querySelectorAll(".stat-number");

    counters.forEach(counter => {
        const target = parseInt(counter.innerText);
        let current = 0;

        const increment = Math.ceil(target / 50);

        const update = () => {
            current += increment;

            if (current >= target) {
                counter.innerText = target;
            } else {
                counter.innerText = current;
                requestAnimationFrame(update);
            }
        };

        update();
    });
}

document.addEventListener("DOMContentLoaded", animateCounters);


/* -------------------------------
   2. 3D CARD HOVER EFFECT
-------------------------------- */

const cards = document.querySelectorAll(".card");

cards.forEach(card => {
    card.addEventListener("mousemove", (e) => {
        const rect = card.getBoundingClientRect();

        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        const centerX = rect.width / 2;
        const centerY = rect.height / 2;

        const rotateX = (y - centerY) / 18;
        const rotateY = (centerX - x) / 18;

        card.style.transform =
            `rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(1.04)`;
    });

    card.addEventListener("mouseleave", () => {
        card.style.transform = "rotateX(0) rotateY(0) scale(1)";
    });
});


/* -------------------------------
   3. RIPPLE EFFECT (FIXED FOR <a>)
-------------------------------- */

const clickable = document.querySelectorAll(".btn, button");

clickable.forEach(el => {
    el.addEventListener("click", function (e) {

        const circle = document.createElement("span");

        const diameter = Math.max(this.clientWidth, this.clientHeight);
        const radius = diameter / 2;

        circle.style.width = circle.style.height = `${diameter}px`;

        circle.style.left = `${e.offsetX - radius}px`;
        circle.style.top = `${e.offsetY - radius}px`;

        circle.classList.add("ripple");

        const ripple = this.getElementsByClassName("ripple")[0];
        if (ripple) ripple.remove();

        this.appendChild(circle);
    });
});


/* -------------------------------
   4. BACKGROUND GLOW EFFECT
-------------------------------- */

document.addEventListener("mousemove", (e) => {
    document.body.style.backgroundPosition =
        `${e.clientX / 40}px ${e.clientY / 40}px`;
});


/* -------------------------------
   5. SIDEBAR ACTIVE LINK (AUTO FIX)
-------------------------------- */

const links = document.querySelectorAll(".sidebar a");

links.forEach(link => {
    if (link.href === window.location.href) {
        link.classList.add("active");
    }

    link.addEventListener("click", () => {
        links.forEach(l => l.classList.remove("active"));
        link.classList.add("active");
    });
});


/* -------------------------------
   6. CHATBOT (FIXED - SINGLE FUNCTION)
-------------------------------- */

async function sendMessage() {
    const input = document.getElementById("user-input");
    if (!input) return;

    let message = input.value;

    if (message.trim() === "") return;

    const chatBox = document.getElementById("chat-box");

    chatBox.innerHTML += `<div class="message user">${message}</div>`;
    input.value = "";

    chatBox.innerHTML += `<div class="message ai typing" id="typing">AI is typing...</div>`;
    chatBox.scrollTop = chatBox.scrollHeight;

    try {
        let response = await fetch("/ask_ai", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question: message })
        });

        let data = await response.json();

        const typing = document.getElementById("typing");
        if (typing) typing.remove();

        chatBox.innerHTML += `<div class="message ai">${data.answer}</div>`;
        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (error) {
        console.error("Chat error:", error);
    }
}


/* ENTER KEY SEND (SAFE) */

document.addEventListener("DOMContentLoaded", function () {
    const input = document.getElementById("user-input");

    if (input) {
        input.addEventListener("keypress", function (e) {
            if (e.key === "Enter") {
                sendMessage();
            }
        });
    }
});


/* -------------------------------
   7. LOADER (SAFE FIX)
-------------------------------- */

window.onload = () => {
    const loader = document.getElementById("loader");
    if (loader) {
        loader.style.opacity = "0";
        setTimeout(() => {
            loader.style.display = "none";
        }, 500);
    }
};


/* -------------------------------
   OPTIONAL: HOVER SOUND
-------------------------------- */

// cards.forEach(card=>{
//     card.addEventListener("mouseenter", hoverSound);
// });