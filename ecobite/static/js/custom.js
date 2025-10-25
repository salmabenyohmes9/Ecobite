// EcoBites Custom JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Animation des cartes au chargement
    animateCards();
    
    // Gestion des tooltips Bootstrap
    initTooltips();
    
    // Gestion des confirmations de suppression
    initDeleteConfirmations();
    
    // Auto-hide les alertes après 5 secondes
    autoHideAlerts();
    
    // Amélioration des formulaires
    enhanceForms();
});

function animateCards() {
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
        card.classList.add('fade-in');
    });
}

function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

function initDeleteConfirmations() {
    const deleteButtons = document.querySelectorAll('.btn-delete-confirm');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Êtes-vous sûr de vouloir supprimer cet élément ? Cette action est irréversible.')) {
                e.preventDefault();
            }
        });
    });
}

function autoHideAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

function enhanceForms() {
    // Ajout de classes Bootstrap aux éléments de formulaire manquants
    const formElements = document.querySelectorAll('input, select, textarea');
    formElements.forEach(element => {
        if (!element.classList.contains('form-control') && element.type !== 'checkbox' && element.type !== 'radio') {
            element.classList.add('form-control');
        }
    });
    
    // Amélioration des selects multiples
    const multipleSelects = document.querySelectorAll('select[multiple]');
    multipleSelects.forEach(select => {
        select.style.minHeight = '120px';
    });
}

// Fonction utilitaire pour formater les nombres
function formatNumber(number, decimals = 0) {
    return new Intl.NumberFormat('fr-FR', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    }).format(number);
}

// Fonction pour calculer le score de bien-être
function calculateWellnessScore(physicalScore, nutritionalScore) {
    return (physicalScore + nutritionalScore) / 2;
}

// Fonction pour déterminer le niveau d'impact environnemental
function getEnvironmentalImpact(score) {
    if (score < 2) return { level: 'low', text: 'Faible', class: 'impact-low' };
    if (score < 5) return { level: 'medium', text: 'Modéré', class: 'impact-medium' };
    return { level: 'high', text: 'Élevé', class: 'impact-high' };
}