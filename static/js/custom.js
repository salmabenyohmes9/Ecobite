// JavaScript personnalisé pour EcoBites

document.addEventListener('DOMContentLoaded', function() {
    // Initialiser les tooltips Bootstrap
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Animation des compteurs dans le dashboard
    animateCounters();

    // Gestionnaire pour les exports RDF
    setupRDFExports();

    // Validation des formulaires
    setupFormValidation();

    // Recherche en temps réel
    setupLiveSearch();
});

function animateCounters() {
    // Animer les compteurs numériques dans le dashboard
    const counters = document.querySelectorAll('.stat-card h2');

    counters.forEach(counter => {
        const target = parseInt(counter.textContent);
        if (target > 0) {
            let current = 0;
            const increment = target / 50;
            const timer = setInterval(() => {
                current += increment;
                if (current >= target) {
                    current = target;
                    clearInterval(timer);
                }
                counter.textContent = Math.floor(current);
            }, 30);
        }
    });
}

function setupRDFExports() {
    // Gestionnaire pour les boutons d'export RDF
    const rdfButtons = document.querySelectorAll('[href*="rdf"]');

    rdfButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            // Afficher un indicateur de chargement
            this.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Export en cours...';

            // Remettre le texte original après 2 secondes
            setTimeout(() => {
                this.innerHTML = this.innerHTML.replace('Export en cours...', 'Export RDF');
            }, 2000);
        });
    });
}

function setupFormValidation() {
    // Validation des formulaires avec feedback visuel
    const forms = document.querySelectorAll('.needs-validation');

    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

function setupLiveSearch() {
    // Recherche en temps réel pour les listes
    const searchInputs = document.querySelectorAll('.live-search');

    searchInputs.forEach(input => {
        input.addEventListener('input', function() {
            const query = this.value.toLowerCase();
            const table = document.querySelector(this.dataset.target);
            const rows = table.querySelectorAll('tbody tr');

            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if (text.includes(query)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    });
}

// Fonction utilitaire pour formater les nombres
function formatNumber(num, decimals = 0) {
    return parseFloat(num).toFixed(decimals);
}

// Fonction pour calculer l'IMC
function calculateIMC(poids, taille) {
    if (taille > 0) {
        return (poids / Math.pow(taille / 100, 2)).toFixed(1);
    }
    return 0;
}

// Fonction pour déterminer la catégorie d'IMC
function getIMCCategory(imc) {
    if (imc < 18.5) return { category: 'Maigreur', class: 'bg-warning' };
    if (imc < 25) return { category: 'Normal', class: 'bg-success' };
    if (imc < 30) return { category: 'Surpoids', class: 'bg-warning' };
    return { category: 'Obésité', class: 'bg-danger' };
}

// Export des fonctions pour utilisation globale
window.EcoBites = {
    formatNumber,
    calculateIMC,
    getIMCCategory,
    animateCounters
};
