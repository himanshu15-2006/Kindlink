document.addEventListener("DOMContentLoaded", () => {
    let ngosData = [];
    let storiesData = [];
    let leafletMap = null;
    let currentUser = null; // Stores logged in state

    // Load Initial Data
    Promise.all([
        fetch('/api/ngos').then(res => res.json()),
        fetch('/api/stories').then(res => res.json()),
        fetch('/api/leaderboard').then(res => res.json())
    ]).then(([ngos, stories, leaderboard]) => {
        ngosData = ngos;
        storiesData = stories;

        renderFeaturedNGOs();
        renderReelsFeed();
        renderNGOFullList();
        renderLeaderboard(leaderboard);
        populateDonateDropdown();
        updateAuthGateUI();
    });

    // Navigation Tab Controller
    const navButtons = document.querySelectorAll('.nav-btn');
    const tabPages = document.querySelectorAll('.tab-page');

    function switchTab(targetTabId) {
        tabPages.forEach(page => page.classList.remove('active'));
        navButtons.forEach(btn => btn.classList.remove('active'));

        const activePage = document.getElementById(targetTabId);
        if (activePage) activePage.classList.add('active');

        const activeBtn = document.querySelector(`[data-tab="${targetTabId}"]`);
        if (activeBtn) activeBtn.classList.add('active');

        if (targetTabId !== 'tab-home') pauseAllReelVideos();
        if (targetTabId === 'tab-map' && !leafletMap) initMap();
    }

    navButtons.forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            switchTab(btn.dataset.tab);
        });
    });

    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('switch-tab')) {
            e.preventDefault();
            switchTab(e.target.dataset.target);
        }
    });

    // Featured NGO Cards
    function renderFeaturedNGOs() {
        const container = document.getElementById('featured-ngos');
        container.innerHTML = ngosData.slice(0, 4).map(ngo => `
            <div class="ngo-card">
                <h3>${ngo.name}</h3>
                <p>📍 ${ngo.location}</p>
                <button class="btn btn-outline full-width" onclick="selectNgoAndDonate(${ngo.id})">Donate</button>
            </div>
        `).join('');
    }

    // Render Video & Image Reel Stories
    function renderReelsFeed() {
        const feed = document.getElementById('reels-feed');
        feed.innerHTML = storiesData.map(story => {
            const mediaTag = story.type === 'video' 
                ? `<video class="reel-media reel-video" loop muted playsinline preload="metadata"><source src="${story.media_url}" type="video/mp4"></video>`
                : `<img src="${story.media_url}" class="reel-media" alt="Cause image">`;

            return `
                <div class="reel-card">
                    ${mediaTag}
                    <div class="reel-overlay">
                        <span class="category-tag">${story.category || 'Social Cause'}</span>
                        <h3>${story.user} ${story.verified ? '✓' : ''}</h3>
                        <p>📍 ${story.location} • <span class="${story.urgency_class}">${story.urgency}</span></p>
                        <p style="margin-top:6px; font-size:13px; line-height:1.4;">${story.caption}</p>
                    </div>
                </div>
            `;
        }).join('');

        setupIntersectionObserver();
    }

    function setupIntersectionObserver() {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                const video = entry.target.querySelector('video');
                if (video) {
                    if (entry.isIntersecting) {
                        video.play().catch(() => {});
                    } else {
                        video.pause();
                    }
                }
            });
        }, { threshold: 0.8 });

        document.querySelectorAll('.reel-card').forEach(card => observer.observe(card));
    }

    function pauseAllReelVideos() {
        document.querySelectorAll('.reel-video').forEach(video => video.pause());
    }

    function renderNGOFullList() {
        const list = document.getElementById('ngo-full-list');
        list.innerHTML = ngosData.map(ngo => `
            <div class="ngo-list-item">
                <h4>${ngo.name}</h4>
                <p>📍 ${ngo.location}</p>
                <p>📞 ${ngo.phone}</p>
                <button class="btn btn-outline btn-small" style="margin-top:8px;" onclick="selectNgoAndDonate(${ngo.id})">Donate</button>
            </div>
        `).join('');
    }

    function initMap() {
        leafletMap = L.map('leaflet-map').setView([18.5204, 73.8567], 11);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(leafletMap);

        ngosData.forEach(ngo => {
            L.marker([ngo.lat, ngo.lng])
                .addTo(leafletMap)
                .bindPopup(`<b>${ngo.name}</b><br>${ngo.location}<br>${ngo.phone}`);
        });
    }

    // AUTHENTICATION GUARD LOGIC
    function updateAuthGateUI() {
        const donateGate = document.getElementById('donate-auth-gate');
        const donateArea = document.getElementById('donate-content-area');
        const postGate = document.getElementById('post-auth-gate');
        const postArea = document.getElementById('post-content-area');
        const profileGate = document.getElementById('profile-auth-gate');
        const profileArea = document.getElementById('profile-content-area');

        const userPill = document.getElementById('user-status-pill');
        const loginBtn = document.getElementById('nav-login-btn');
        const logoutBtn = document.getElementById('nav-logout-btn');

        if (currentUser) {
            // Unlocked State
            if (donateGate) donateGate.classList.add('hidden');
            if (donateArea) donateArea.style.opacity = '1';
            if (postGate) postGate.classList.add('hidden');
            if (postArea) postArea.style.opacity = '1';
            if (profileGate) profileGate.classList.add('hidden');
            if (profileArea) profileArea.classList.remove('hidden');

            userPill.classList.remove('hidden');
            userPill.textContent = `👤 ${currentUser.name} (Logged In)`;
            loginBtn.classList.add('hidden');
            logoutBtn.classList.remove('hidden');

            document.getElementById('profile-user-name').textContent = currentUser.name;
        } else {
            // Locked State
            if (donateGate) donateGate.classList.remove('hidden');
            if (donateArea) donateArea.style.opacity = '0.4';
            if (postGate) postGate.classList.remove('hidden');
            if (postArea) postArea.style.opacity = '0.4';
            if (profileGate) profileGate.classList.remove('hidden');
            if (profileArea) profileArea.classList.add('hidden');

            userPill.classList.add('hidden');
            loginBtn.classList.remove('hidden');
            logoutBtn.classList.add('hidden');
        }
    }

    // Login Form
    document.getElementById('form-login').addEventListener('submit', (e) => {
        e.preventDefault();
        const email = document.getElementById('login-email').value;
        currentUser = { name: email.split('@')[0] || "Samarth Vaidya", email };
        alert(`Welcome back, ${currentUser.name}! You are now logged in.`);
        updateAuthGateUI();
        switchTab('tab-home');
    });

    // Register Form
    document.getElementById('form-register').addEventListener('submit', (e) => {
        e.preventDefault();
        const name = document.getElementById('reg-name').value;
        const email = document.getElementById('reg-email').value;
        currentUser = { name, email };
        alert(`Account created successfully! Welcome to KINDLINK, ${name}.`);
        updateAuthGateUI();
        switchTab('tab-home');
    });

    // Logout
    document.getElementById('nav-logout-btn').addEventListener('click', () => {
        currentUser = null;
        alert("You have logged out.");
        updateAuthGateUI();
        switchTab('tab-home');
    });

    // Execute Donation
    document.getElementById('btn-process-donate').addEventListener('click', () => {
        if (!currentUser) {
            alert("Registration or Login required before making a donation!");
            return switchTab('tab-login');
        }
        openCheckout();
    });

    // Demo checkout: nothing is charged and no payment details are collected
    function openCheckout() {
        const amount = Number(document.getElementById('donate-amount').value);
        if (!(amount >= 1)) return alert('Please enter an amount of at least ₹1.');
        const ngo = ngosData.find(n => n.id == document.getElementById('donate-ngo-select').value);
        const selects = document.querySelectorAll('#donate-content-area select');
        const method = selects[selects.length - 1].value;
        const sample = method.startsWith('UPI') ? 'UPI ID: demo@upi'
            : method.startsWith('Bank') ? 'Account: DEMO-ACCOUNT' : 'Card: **** **** **** 0000';

        const box = document.createElement('dialog');
        box.className = 'checkout';
        box.innerHTML = `
            <p class="demo-tag">DEMO PAYMENT - no money is moved</p>
            <h3>₹${amount.toLocaleString('en-IN')}</h3>
            <p>To: ${ngo.name}</p>
            <p>${method}</p>
            <p><code>${sample}</code></p>
            <button class="btn btn-primary full-width pay">Simulate Payment</button>
            <button class="btn btn-outline full-width close">Cancel</button>`;
        document.body.appendChild(box);
        box.showModal();
        box.addEventListener('close', () => box.remove());
        box.querySelector('.close').onclick = () => box.close();
        box.querySelector('.pay').onclick = () => {
            box.innerHTML = '<p>⏳ Processing demo payment...</p>';
            setTimeout(() => {
                box.innerHTML = `
                    <p class="demo-tag">DEMO RECEIPT - not proof of payment</p>
                    <h3>✅ Simulation complete</h3>
                    <p>₹${amount.toLocaleString('en-IN')} to ${ngo.name}</p>
                    <p>Reference: DEMO-${Date.now()}</p>
                    <button class="btn btn-primary full-width close">Done</button>`;
                box.querySelector('.close').onclick = () => box.close();
            }, 1500);
        };
    }

    // Post Cause Form
    document.getElementById('btn-submit-post').addEventListener('click', () => {
        if (!currentUser) {
            alert("Registration or Login required before publishing media stories!");
            return switchTab('tab-login');
        }

        const category = document.getElementById('post-category').value;
        const location = document.getElementById('post-location').value;
        const urgency = document.getElementById('post-urgency').value;
        const media_url = document.getElementById('post-video-url').value;
        const caption = document.getElementById('post-caption').value;

        if (!caption) return alert('Please provide a cause description.');

        fetch('/api/stories', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user: currentUser.name, category, location, urgency, media_url, caption })
        }).then(res => res.json()).then(data => {
            if (data.success) {
                alert('Media story posted successfully!');
                storiesData.unshift(data.story);
                renderReelsFeed();
                switchTab('tab-home');
            }
        });
    });

    // Leaderboard & Donation Dropdowns
    function renderLeaderboard(data) {
        const tbody = document.getElementById('leaderboard-body');
        tbody.innerHTML = data.map(item => `
            <tr>
                <td><strong>#${item.rank}</strong></td>
                <td>${item.name}</td>
                <td>${item.badge}</td>
                <td>${item.donations}</td>
                <td>${item.hours} hrs</td>
                <td><strong>${item.points} pts</strong></td>
            </tr>
        `).join('');
    }

    function populateDonateDropdown() {
        const select = document.getElementById('donate-ngo-select');
        select.innerHTML = ngosData.map(ngo => `<option value="${ngo.id}">${ngo.name} (${ngo.location})</option>`).join('');
        select.addEventListener('change', (e) => updateNgoInfoPanel(e.target.value));
        if (ngosData.length) updateNgoInfoPanel(ngosData[0].id);
    }

    function updateNgoInfoPanel(ngoId) {
        const ngo = ngosData.find(n => n.id == ngoId);
        const panel = document.getElementById('ngo-details-panel');
        if (!ngo) return;

        panel.innerHTML = `
            <h3>${ngo.name}</h3>
            <p><strong>Verified NGO Organization</strong></p><br>
            <p>📍 <strong>Location:</strong> ${ngo.location}</p>
            <p>📞 <strong>Phone:</strong> ${ngo.phone}</p>
            <p>✉️ <strong>Email:</strong> ${ngo.email}</p>
            <p>💳 <strong>UPI ID:</strong> <code>${ngo.upi}</code></p>
            <p>🏦 <strong>Bank Account:</strong> <code>${ngo.bank}</code></p>
        `;
    }

    window.selectNgoAndDonate = function(ngoId) {
        switchTab('tab-donate');
        document.getElementById('donate-ngo-select').value = ngoId;
        updateNgoInfoPanel(ngoId);
    };

    // AI Recommendations
    function getRecommendations() {
        const query = document.getElementById('ai-query').value.trim();
        const box = document.getElementById('ai-results');
        if (!query) return alert('Please type what you want to support.');

        fetch('/api/recommend?q=' + encodeURIComponent(query))
            .then(res => res.json())
            .then(results => {
                box.innerHTML = results.length ? results.map((r, i) => `
                    <div class="ngo-card">
                        ${i === 0 ? '<p><strong>🏆 Top ranked for you</strong></p>' : ''}
                        <h3>${r.name}</h3>
                        <p>📍 ${r.location}</p>
                        <p>✨ ${r.match}% match: ${r.reason}</p>
                        <p>🍲 Food need: ${r.food}% • 💰 Money need: ${r.money}%</p>
                        <p><small>Need levels are sample data</small></p>
                        <button class="btn btn-outline full-width" onclick="selectNgoAndDonate(${r.id})">Donate</button>
                    </div>
                `).join('') : '<p>No match found. Try words like food, education, health or animals.</p>';
            });
    }
    document.getElementById('btn-ai-recommend').addEventListener('click', getRecommendations);
    document.getElementById('ai-query').addEventListener('keydown', e => { if (e.key === 'Enter') getRecommendations(); });

    // Auth Tab Switchers
    document.getElementById('btn-show-login').addEventListener('click', () => {
        document.getElementById('form-login').classList.add('active');
        document.getElementById('form-register').classList.remove('active');
        document.getElementById('btn-show-login').classList.add('active');
        document.getElementById('btn-show-register').classList.remove('active');
    });

    document.getElementById('btn-show-register').addEventListener('click', () => {
        document.getElementById('form-register').classList.add('active');
        document.getElementById('form-login').classList.remove('active');
        document.getElementById('btn-show-register').classList.add('active');
        document.getElementById('btn-show-login').classList.remove('active');
    });
});