/* Luxury Dark E-Commerce Core Frontend JavaScript Script */

const API_BASE = "/api";
const AI_SERVICE_BASE = "http://127.0.0.1:8001/api";

// Active session state tracker
const state = {
    user: JSON.parse(localStorage.getItem("eco_user")) || null,
    token: localStorage.getItem("eco_token") || null,
    cart: [],
    wishlist: []
};

// UI Initializations
document.addEventListener("DOMContentLoaded", () => {
    initAuthUI();
    initSearchActions();
    initChatbot();
    loadCatalog();
    loadCart();
    loadRecommendations();
});

// -- AUTHENTICATION ENGINE --
function initAuthUI() {
    const authLink = document.getElementById("nav-auth-link");
    if (!authLink) return;

    if (state.token && state.user) {
        authLink.innerText = `Sign Out (${state.user.first_name || 'User'})`;
        authLink.href = "#";
        authLink.onclick = (e) => {
            e.preventDefault();
            logout();
        };
    } else {
        authLink.innerText = "Sign In / Join";
        authLink.href = "#";
        authLink.onclick = (e) => {
            e.preventDefault();
            showAuthModal();
        };
    }
}

function showAuthModal() {
    // Generate simple modal HTML dynamically if not in DOM
    let modal = document.getElementById("auth-modal");
    if (!modal) {
        modal = document.createElement("div");
        modal.id = "auth-modal";
        modal.className = "modal";
        modal.innerHTML = `
            <div class="modal-content glass-panel">
                <button class="close-modal" onclick="toggleModal('auth-modal', false)">&times;</button>
                <h2 style="margin-bottom: 25px;" class="gold-text">Luxury Atelier Sign-In</h2>
                
                <div id="auth-form-container">
                    <input type="email" id="auth-email" class="chatbot-input" placeholder="Email Address" style="width: 100%; margin-bottom: 15px; padding: 14px;"><br>
                    <input type="password" id="auth-password" class="chatbot-input" placeholder="Password" style="width: 100%; margin-bottom: 20px; padding: 14px;"><br>
                    <button class="btn btn-primary" onclick="loginSubmit()" style="width: 100%; margin-bottom: 15px;">Enter Atelier</button>
                    
                    <div style="margin: 15px 0; color: var(--text-secondary); font-size: 13px;">— OR —</div>
                    
                    <button class="btn btn-secondary" onclick="googleLoginSubmit()" style="width: 100%; margin-bottom: 20px; border-color: #4285F4; box-shadow: 0 4px 10px rgba(66, 133, 244, 0.25);">
                        Google One-Tap Login
                    </button>
                    
                    <div style="font-size: 13px; color: var(--text-secondary);">
                        New guest? <a href="#" onclick="toggleAuthMode(true); return false;" style="color: var(--accent-gold); text-decoration: none;">Create profile</a>
                    </div>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
    }
    toggleModal("auth-modal", true);
}

function toggleAuthMode(toRegister) {
    const container = document.getElementById("auth-form-container");
    if (!container) return;

    if (toRegister) {
        container.innerHTML = `
            <input type="text" id="reg-firstname" class="chatbot-input" placeholder="First Name" style="width: 100%; margin-bottom: 15px; padding: 14px;"><br>
            <input type="text" id="reg-lastname" class="chatbot-input" placeholder="Last Name" style="width: 100%; margin-bottom: 15px; padding: 14px;"><br>
            <input type="email" id="reg-email" class="chatbot-input" placeholder="Email Address" style="width: 100%; margin-bottom: 15px; padding: 14px;"><br>
            <input type="password" id="reg-password" class="chatbot-input" placeholder="Desired Password" style="width: 100%; margin-bottom: 20px; padding: 14px;"><br>
            <button class="btn btn-primary" onclick="registerSubmit()" style="width: 100%; margin-bottom: 15px;">Submit Request</button>
            <div style="font-size: 13px; color: var(--text-secondary);">
                Already registered? <a href="#" onclick="toggleAuthMode(false); return false;" style="color: var(--accent-gold); text-decoration: none;">Sign In</a>
            </div>
        `;
    } else {
        container.innerHTML = `
            <input type="email" id="auth-email" class="chatbot-input" placeholder="Email Address" style="width: 100%; margin-bottom: 15px; padding: 14px;"><br>
            <input type="password" id="auth-password" class="chatbot-input" placeholder="Password" style="width: 100%; margin-bottom: 20px; padding: 14px;"><br>
            <button class="btn btn-primary" onclick="loginSubmit()" style="width: 100%; margin-bottom: 15px;">Enter Atelier</button>
            <div style="margin: 15px 0; color: var(--text-secondary); font-size: 13px;">— OR —</div>
            <button class="btn btn-secondary" onclick="googleLoginSubmit()" style="width: 100%; margin-bottom: 20px;">Google One-Tap Login</button>
            <div style="font-size: 13px; color: var(--text-secondary);">
                New guest? <a href="#" onclick="toggleAuthMode(true); return false;" style="color: var(--accent-gold); text-decoration: none;">Create profile</a>
            </div>
        `;
    }
}

async function loginSubmit() {
    const email = document.getElementById("auth-email").value;
    const password = document.getElementById("auth-password").value;

    try {
        const res = await fetch(`${API_BASE}/accounts/login/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });
        const data = await res.json();

        if (res.ok) {
            saveSession(data.access, data.user);
            location.reload();
        } else {
            alert(data.error || "Login credentials rejected");
        }
    } catch (e) {
        alert("Atelier system offline");
    }
}

async function registerSubmit() {
    const first_name = document.getElementById("reg-firstname").value;
    const last_name = document.getElementById("reg-lastname").value;
    const email = document.getElementById("reg-email").value;
    const password = document.getElementById("reg-password").value;

    try {
        const res = await fetch(`${API_BASE}/accounts/register/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ first_name, last_name, email, password })
        });
        const data = await res.json();

        if (res.ok) {
            // Trigger OTP Verify input layout
            showOtpInput(email);
        } else {
            alert(JSON.stringify(data));
        }
    } catch (e) {
        alert("Registration failed. Network error.");
    }
}

function showOtpInput(email) {
    const container = document.getElementById("auth-form-container");
    if (!container) return;

    container.innerHTML = `
        <p style="margin-bottom: 20px; font-size:14px; color: var(--text-secondary);">A verification OTP was sent to <strong>${email}</strong>. Check your console log if running locally without SMTP.</p>
        <input type="text" id="otp-code" class="chatbot-input" placeholder="Enter 6-Digit OTP" maxlength="6" style="width: 100%; margin-bottom: 20px; padding: 14px; text-align: center; letter-spacing: 4px; font-size:18px;"><br>
        <button class="btn btn-primary" onclick="verifyOtpSubmit('${email}')" style="width: 100%; margin-bottom: 15px;">Verify OTP</button>
    `;
}

async function verifyOtpSubmit(email) {
    const otp = document.getElementById("otp-code").value;

    try {
        const res = await fetch(`${API_BASE}/accounts/verify-otp/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, otp })
        });
        const data = await res.json();

        if (res.ok) {
            saveSession(data.access, data.user);
            location.reload();
        } else {
            alert(data.error || "Incorrect OTP");
        }
    } catch (e) {
        alert("OTP Verification request failed.");
    }
}

async function googleLoginSubmit() {
    // Simulated Google Login Flow
    const mockEmail = prompt("Enter mock google user name (e.g. creative_buyer):");
    if (!mockEmail) return;
    const credential = `mock_${mockEmail}`;

    try {
        const res = await fetch(`${API_BASE}/accounts/google/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ credential })
        });
        const data = await res.json();

        if (res.ok) {
            saveSession(data.access, data.user);
            location.reload();
        } else {
            alert("OAuth verification failed");
        }
    } catch (e) {
        alert("OAuth system unavailable");
    }
}

function saveSession(token, user) {
    localStorage.setItem("eco_token", token);
    localStorage.setItem("eco_user", JSON.stringify(user));
    state.token = token;
    state.user = user;
}

function logout() {
    localStorage.removeItem("eco_token");
    localStorage.removeItem("eco_user");
    location.reload();
}

function toggleModal(id, show) {
    const modal = document.getElementById(id);
    if (modal) {
        if (show) modal.classList.add("active");
        else modal.classList.remove("active");
    }
}

// -- VOICE & IMAGE SEARCH TRIGGERS --
function initSearchActions() {
    const searchInput = document.getElementById("smart-search-input");
    if (!searchInput) return;

    // Trigger Search on Enter key
    searchInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            triggerSmartSearch(searchInput.value, "text");
        }
    });
}

function triggerVoiceSearch() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        alert("Speech Recognition API is not supported in this browser. Please use Chrome/Safari.");
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    const micBtn = document.getElementById("mic-search-btn");
    if (micBtn) micBtn.style.color = "var(--accent-purple)";

    recognition.start();

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        console.log(`[Voice Search Result] Captured: ${transcript}`);
        const input = document.getElementById("smart-search-input");
        if (input) {
            input.value = transcript;
            triggerSmartSearch(transcript, "voice");
        }
    };

    recognition.onerror = (e) => {
        console.error("[Voice Search Error] Speech recognition issue: ", e);
    };

    recognition.onend = () => {
        if (micBtn) micBtn.style.color = "var(--text-secondary)";
    };
}

function triggerImageSearch() {
    const fileInput = document.createElement("input");
    fileInput.type = "file";
    fileInput.accept = "image/*";
    
    fileInput.onchange = async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        console.log(`[Image Search File] Uploading: ${file.name}`);
        const formData = new FormData();
        formData.append("file", file);

        // Visual highlights loader feedback
        const searchInput = document.getElementById("smart-search-input");
        if (searchInput) searchInput.value = `Uploading visual search: ${file.name}...`;

        try {
            const res = await fetch(`${AI_SERVICE_BASE}/search/image`, {
                method: "POST",
                body: formData
            });
            const data = await res.json();
            
            if (res.ok && data.product_ids) {
                if (searchInput) searchInput.value = `Image analysis matched tag: ${data.mapped_tag || "luxury"}`;
                // Render products matching IDs
                renderSearchedIds(data.product_ids, `Visual Match (Detected: ${data.mapped_tag || 'Item'})`);
            } else {
                alert("AI service image indexing failed");
            }
        } catch (err) {
            console.error(err);
            alert("AI search microservice is offline");
        }
    };
    
    fileInput.click();
}

async function triggerSmartSearch(query, type) {
    if (!query) return;
    try {
        const res = await fetch(`${API_BASE}/products/search/?q=${encodeURIComponent(query)}&type=${type}`);
        const data = await res.json();
        renderProducts(data.results, `${data.source || 'Search Results'}`);
    } catch (e) {
        console.error("Search API lookup failed:", e);
    }
}

async function renderSearchedIds(ids, source) {
    if (!ids || ids.length === 0) return;
    try {
        // Query detailed product entries from database
        const productsList = [];
        for (const id of ids) {
            const res = await fetch(`${API_BASE}/products/${id}/`);
            if (res.ok) {
                const prod = await res.json();
                productsList.push(prod);
            }
        }
        renderProducts(productsList, source);
    } catch (err) {
        console.error(err);
    }
}

// -- CATALOG LOADER --
async function loadCatalog() {
    const container = document.getElementById("products-catalog-grid");
    if (!container) return;

    try {
        const res = await fetch(`${API_BASE}/products/`);
        const data = await res.json();
        renderProducts(data.results || data, "Explore Luxury Creations");
    } catch (e) {
        console.error("Catalog products fetch failed:", e);
        container.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--text-secondary)">Failed to connect to the atelier server. Check PostgreSQL.</div>`;
    }
}

function renderProducts(products, titleText) {
    const container = document.getElementById("products-catalog-grid");
    const title = document.getElementById("catalog-title");
    if (!container) return;

    if (title && titleText) {
        title.innerText = titleText;
    }

    if (!products || products.length === 0) {
        container.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: var(--text-secondary)">No items match the query.</div>`;
        return;
    }

    container.innerHTML = products.map(p => `
        <div class="product-card glass-panel purple-glow" onclick="location.href='/product/${p.id}/'">
            <div class="product-img-wrapper">
                <img src="${p.image_url || p.image || '/static/img/placeholder.jpg'}" alt="${p.name}">
            </div>
            <div class="product-details">
                <h3 style="font-size: 16px; margin-bottom: 8px;">${p.name}</h3>
                <p style="font-size: 13px; color: var(--text-secondary); margin-bottom: 12px; height: 38px; overflow: hidden;">${p.description}</p>
                <div class="product-meta">
                    <span class="product-price gold-text">INR ${p.price}</span>
                    <span style="font-size: 13px; color: var(--accent-gold);">★ ${p.rating}</span>
                </div>
            </div>
        </div>
    `).join('');
}

// -- RECOMMENDATION SYSTEM CLIENT --
async function loadRecommendations() {
    const container = document.getElementById("recommendations-flow");
    if (!container) return;

    const fallbackUser = 1;
    const uid = state.user ? state.user.id : fallbackUser;

    try {
        const res = await fetch(`${AI_SERVICE_BASE}/recommendations/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user_id: uid, limit: 6 })
        });
        const data = await res.json();
        
        if (res.ok && data.recommended_products) {
            container.innerHTML = data.recommended_products.map(p => `
                <div class="category-card glass-panel gold-glow" style="min-width: 240px; height: 260px;" onclick="location.href='/product/${p.id}/'">
                    <div style="height: 120px; display: flex; align-items:center; justify-content:center;">
                        <img src="${p.image_url || '/static/img/placeholder.jpg'}" style="max-height: 100%; max-width: 100%; object-fit: contain;">
                    </div>
                    <div style="margin-top: 15px;">
                        <h4 style="font-size: 14px; margin-bottom: 5px;">${p.name}</h4>
                        <p class="gold-text" style="font-weight: 700;">INR ${p.price}</p>
                    </div>
                </div>
            `).join('');
        }
    } catch (e) {
        console.log("FastAPI recommendation service offline. Caching inactive.");
    }
}

// -- CART ENGINE --
async function loadCart() {
    const tableBody = document.getElementById("cart-table-body");
    const totalPriceEl = document.getElementById("cart-total-price");
    if (!tableBody) return;

    try {
        const res = await fetch(`${API_BASE}/orders/cart/`);
        const data = await res.json();

        if (res.ok) {
            state.cart = data.cart;
            if (data.cart.length === 0) {
                tableBody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: var(--text-secondary); padding: 40px 0;">Your cart is currently empty.</td></tr>`;
            } else {
                tableBody.innerHTML = data.cart.map(item => `
                    <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                        <td style="padding: 20px 0; display:flex; align-items:center; gap: 15px;">
                            <img src="${item.image_url || '/static/img/placeholder.jpg'}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 8px;">
                            <span>${item.name}</span>
                        </td>
                        <td style="padding: 20px 0;">INR ${item.price}</td>
                        <td style="padding: 20px 0;">
                            <button onclick="updateCartQuantity(${item.product_id}, -1)" style="background:transparent; border:1px solid var(--border-color); color:var(--text-primary); padding: 3px 8px; cursor:pointer;">-</button>
                            <span style="margin: 0 10px;">${item.quantity}</span>
                            <button onclick="updateCartQuantity(${item.product_id}, 1)" style="background:transparent; border:1px solid var(--border-color); color:var(--text-primary); padding: 3px 8px; cursor:pointer;">+</button>
                        </td>
                        <td style="padding: 20px 0;">INR ${item.subtotal}</td>
                        <td style="padding: 20px 0; text-align: right;">
                            <button onclick="removeFromCart(${item.product_id})" style="background:transparent; border:none; color: #ff4a4a; cursor:pointer;">Remove</button>
                        </td>
                    </tr>
                `).join('');
            }
            if (totalPriceEl) totalPriceEl.innerText = `INR ${data.total_price}`;
        }
    } catch (e) {
        console.error("Cart retrieval failed:", e);
    }
}

async function addToCart(productId, quantity = 1) {
    try {
        const res = await fetch(`${API_BASE}/orders/cart/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ product_id: productId, quantity })
        });
        if (res.ok) {
            alert("Added to cart");
            loadCart();
        }
    } catch (e) {
        alert("Cart add failure");
    }
}

async function updateCartQuantity(productId, delta) {
    try {
        await fetch(`${API_BASE}/orders/cart/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ product_id: productId, quantity: delta })
        });
        loadCart();
    } catch (e) {
        console.error(e);
    }
}

async function removeFromCart(productId) {
    try {
        await fetch(`${API_BASE}/orders/cart/`, {
            method: "DELETE",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ product_id: productId })
        });
        loadCart();
    } catch (e) {
        console.error(e);
    }
}

// -- CHATBOT INTERACTIVE DRAWER --
function initChatbot() {
    // Dynamically inject chatbot drawer if not present
    let panel = document.getElementById("chatbot-panel");
    if (!panel) {
        panel = document.createElement("div");
        panel.id = "chatbot-panel";
        panel.className = "chatbot-panel glass-panel";
        panel.innerHTML = `
            <div class="chatbot-header">
                <span style="font-weight: 600; color: var(--accent-gold);">AI Shop Atelier Concierge</span>
                <button onclick="toggleChat()" style="background:transparent; border:none; color:var(--text-secondary); cursor:pointer; font-size:18px;">&times;</button>
            </div>
            <div class="chatbot-messages" id="chat-messages-box">
                <div class="message bot">Greetings. I am your design and catalog guide. How may I assist you today?</div>
            </div>
            <div class="chatbot-input-area">
                <input type="text" id="chat-message-input" class="chatbot-input" placeholder="Describe what you want..." onkeypress="handleChatEnter(event)">
                <button class="btn btn-primary" onclick="sendChat()" style="padding: 10px 18px; border-radius:20px;">Send</button>
            </div>
        `;
        document.body.appendChild(panel);
    }

    let trigger = document.getElementById("chatbot-trigger");
    if (!trigger) {
        trigger = document.createElement("button");
        trigger.id = "chatbot-trigger";
        trigger.className = "chatbot-trigger";
        trigger.innerHTML = `
            <svg viewBox="0 0 24 24">
                <path d="M12 2C6.477 2 2 6.477 2 12c0 1.892.524 3.662 1.434 5.176l-1.344 4.032a1 1 0 001.265 1.265l4.032-1.344A9.956 9.956 0 0012 22c5.523 0 10-4.477 10-10S17.523 2 12 2zm1 14h-2v-2h2v2zm0-4h-2V7h2v5z"/>
            </svg>
        `;
        trigger.onclick = toggleChat;
        document.body.appendChild(trigger);
    }
}

function toggleChat() {
    const panel = document.getElementById("chatbot-panel");
    if (panel) {
        panel.classList.toggle("active");
    }
}

function handleChatEnter(e) {
    if (e.key === "Enter") sendChat();
}

async function sendChat() {
    const input = document.getElementById("chat-message-input");
    const box = document.getElementById("chat-messages-box");
    if (!input || !box || !input.value.trim()) return;

    const userText = input.value.trim();
    input.value = "";

    // Append User message
    box.innerHTML += `<div class="message user">${userText}</div>`;
    box.scrollTop = box.scrollHeight;

    // Loader
    const loadingId = "msg-loading-" + Date.now();
    box.innerHTML += `<div class="message bot" id="${loadingId}">Typing...</div>`;
    box.scrollTop = box.scrollHeight;

    try {
        const res = await fetch(`${AI_SERVICE_BASE}/chatbot/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: userText, session_id: "atelier_user_session" })
        });
        const data = await res.json();
        
        document.getElementById(loadingId).remove();
        
        if (res.ok) {
            box.innerHTML += `<div class="message bot">${data.response}</div>`;
            // If RAG returned matched source items, display quick links
            if (data.source_products && data.source_products.length > 0) {
                let productsHtml = `<div style="margin-top: 10px; display: flex; gap: 8px; overflow-x: auto; padding-bottom:5px;">`;
                data.source_products.forEach(p => {
                    productsHtml += `
                        <div class="glass-panel" style="min-width: 120px; padding: 6px; font-size:11px; cursor:pointer;" onclick="location.href='/product/${p.id}/'">
                            <span style="font-weight:600; display:block; height:15px; overflow:hidden;">${p.name}</span>
                            <span class="gold-text">INR ${p.price}</span>
                        </div>
                    `;
                });
                productsHtml += `</div>`;
                box.innerHTML += `<div class="message bot" style="background:transparent; border:none; padding:0; width:100%; max-width:100%;">${productsHtml}</div>`;
            }
        } else {
            box.innerHTML += `<div class="message bot">Concierge response failed. Check backend models.</div>`;
        }
    } catch (e) {
        document.getElementById(loadingId).remove();
        box.innerHTML += `<div class="message bot">Concierge offline. Connecting to local server...</div>`;
    }
    box.scrollTop = box.scrollHeight;
}
