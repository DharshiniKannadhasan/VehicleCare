// Base path is set to hit the relative API endpoints on the running Flask port
const API_BASE_URL = '/api';

// Toggle views smoothly between Sign In and Sign Up panels
function toggleAuth(event, screen) {
    event.preventDefault();
    const signinCard = document.getElementById('signin-card');
    const signupCard = document.getElementById('signup-card');

    if (screen === 'signup') {
        signinCard.style.display = 'none';
        signupCard.style.display = 'block';
    } else {
        signupCard.style.display = 'none';
        signinCard.style.display = 'block';
    }
}

// Global initialization setup
document.addEventListener("DOMContentLoaded", () => {
    const token = localStorage.getItem("token");
    if (token) {
        showMainApp();
    }

    // Interactive navigation scroll tracking configurations
    const sections = document.querySelectorAll("section");
    const navLinks = document.querySelectorAll("nav a");
    const header = document.querySelector("header");
    const headerHeight = header ? header.offsetHeight : 70;

    navLinks.forEach(link => {
        link.addEventListener("click", (e) => {
            const targetId = link.getAttribute("href");
            
            if (targetId && targetId.startsWith("#")) {
                e.preventDefault();
                const targetSection = document.querySelector(targetId);

                if (targetSection) {
                    const targetPosition = targetSection.offsetTop - headerHeight;
                    
                    window.scrollTo({
                        top: targetPosition,
                        behavior: "smooth"
                    });
                }
            }
        });
    });

    window.addEventListener("scroll", () => {
        let currentSectionId = "";
        const scrollPosition = window.scrollY + headerHeight + 60; 

        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            const sectionHeight = section.offsetHeight;

            if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {
                currentSectionId = section.getAttribute("id");
            }
        });

        navLinks.forEach(link => {
            link.classList.remove("active");
            if (link.getAttribute("href") === `#${currentSectionId}`) {
                if (!link.classList.contains("btn-nav")) {
                    link.classList.add("active");
                }
            }
        });
    });
});

// Create Account (Sign Up) Submission Handler
async function handleSignUp(event) {
    event.preventDefault();
    const fullName = document.getElementById('register-name').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;

    try {
        const response = await fetch(`${API_BASE_URL}/signup`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ fullName, email, password })
        });

        const data = await response.json();

        if (response.ok) {
            alert(data.message || 'Account created successfully!');
            toggleAuth(event, 'signin'); // Shift client view straight back to login
        } else {
            alert(data.error || 'Registration failed. Try again.');
        }
    } catch (err) {
        console.error(err);
        alert('Cannot connect to Python Server.');
    }
}

// User Session Access (Login) Submission Handler
async function handleLogin(event) {
    event.preventDefault();
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;

    try {
        const response = await fetch(`${API_BASE_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (response.ok) {
            localStorage.setItem("token", data.token); // Secure token placement
            showMainApp();
        } else {
            alert(data.error || "Login validation failed.");
        }
    } catch (err) {
        console.error(err);
        alert("Cannot connect to Python server. Ensure backend is running.");
    }
}

// User Logout Route Handler
function handleLogout(event) {
    event.preventDefault();
    localStorage.removeItem("token");
    document.getElementById('main-application').style.display = 'none';
    document.getElementById('login-screen').style.display = 'flex';
}

function showMainApp() {
    document.getElementById('login-screen').style.display = 'none';
    document.getElementById('main-application').style.display = 'block';
    window.scrollTo({ top: 0, behavior: 'instant' });
}

// New Appointment Submission Handler
async function handleBooking(event) {
    event.preventDefault();

    const bookingData = {
        fullName: document.getElementById('name').value,
        email: document.getElementById('email').value,
        phone: document.getElementById('phone').value,
        vehicle: document.getElementById('vehicle').value,
        serviceType: document.getElementById('service-type').value,
        preferredDate: document.getElementById('date').value,
        preferredTime: document.getElementById('time').value
    };

    try {
        const response = await fetch(`${API_BASE_URL}/bookings`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(bookingData)
        });

        const data = await response.json();

        if (response.ok) {
            alert('Booking Scheduled and Saved to MySQL Database Successfully!');
            event.target.reset(); // clear the booking input fields automatically
        } else {
            alert(data.error || 'Failed to submit booking.');
        }
    } catch (err) {
        console.error(err);
        alert('Server unreachable. Could not save booking.');
    }
}