from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Individu, HistoriqueProgres

@receiver(post_save, sender=Individu)
def sauvegarder_historique_progres(sender, instance, created, **kwargs):
    """Sauvegarder automatiquement l'historique des progrès"""
    if created:  # Seulement pour les nouvelles créations
        # Créer une recommandation automatique (temporairement désactivé)
        # try:
        #     from RecommandationScore.models import RecommandationHybride
        #     RecommandationHybride.generer_recommandation_automatique(instance)
        # except ImportError:
        #     pass  # Si les modèles ne sont pas encore créés
        pass

    if not created:  # Pour les modifications
        # Sauvegarder le poids
        HistoriqueProgres.objects.create(
            individu=instance,
            type_progres='poids',
            valeur=instance.poids
        )

        # Sauvegarder l'IMC
        HistoriqueProgres.objects.create(
            individu=instance,
            type_progres='imc',
            valeur=instance.imc
        )
