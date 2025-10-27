from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.apps import apps
from django.core.management import call_command
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender='AlimentationNutrition.DurabilitéLifestyle')
def sync_durabilite_on_save(sender, instance, created, **kwargs):
    """Auto-sync RDF when DurabilitéLifestyle is saved"""
    try:
        call_command('sync_django_to_rdf')
        logger.info(f"RDF synced after {'creating' if created else 'updating'} DurabilitéLifestyle: {instance.nom}")
    except Exception as e:
        logger.error(f"Failed to sync RDF after DurabilitéLifestyle save: {e}")

@receiver(post_delete, sender='AlimentationNutrition.DurabilitéLifestyle')
def sync_durabilite_on_delete(sender, instance, **kwargs):
    """Auto-sync RDF when DurabilitéLifestyle is deleted"""
    try:
        call_command('sync_django_to_rdf')
        logger.info(f"RDF synced after deleting DurabilitéLifestyle: {instance.nom}")
    except Exception as e:
        logger.error(f"Failed to sync RDF after DurabilitéLifestyle delete: {e}")

@receiver(post_save, sender='AlimentationNutrition.RoutineQuotidienne')
def sync_routine_on_save(sender, instance, created, **kwargs):
    """Auto-sync RDF when RoutineQuotidienne is saved"""
    try:
        call_command('sync_django_to_rdf')
        logger.info(f"RDF synced after {'creating' if created else 'updating'} RoutineQuotidienne: {instance.nom}")
    except Exception as e:
        logger.error(f"Failed to sync RDF after RoutineQuotidienne save: {e}")

@receiver(post_delete, sender='AlimentationNutrition.RoutineQuotidienne')
def sync_routine_on_delete(sender, instance, **kwargs):
    """Auto-sync RDF when RoutineQuotidienne is deleted"""
    try:
        call_command('sync_django_to_rdf')
        logger.info(f"RDF synced after deleting RoutineQuotidienne: {instance.nom}")
    except Exception as e:
        logger.error(f"Failed to sync RDF after RoutineQuotidienne delete: {e}")

@receiver(post_save, sender='userprofil.Individu')
def sync_individu_on_save(sender, instance, created, **kwargs):
    """Auto-sync RDF when Individu is saved"""
    try:
        call_command('sync_django_to_rdf')
        logger.info(f"RDF synced after {'creating' if created else 'updating'} Individu: {instance.nom}")
    except Exception as e:
        logger.error(f"Failed to sync RDF after Individu save: {e}")

@receiver(post_delete, sender='userprofil.Individu')
def sync_individu_on_delete(sender, instance, **kwargs):
    """Auto-sync RDF when Individu is deleted"""
    try:
        call_command('sync_django_to_rdf')
        logger.info(f"RDF synced after deleting Individu: {instance.nom}")
    except Exception as e:
        logger.error(f"Failed to sync RDF after Individu delete: {e}")

@receiver(post_save, sender='AlimentationNutrition.Aliment')
def sync_aliment_on_save(sender, instance, created, **kwargs):
    """Auto-sync RDF when Aliment is saved"""
    try:
        call_command('sync_django_to_rdf')
        logger.info(f"RDF synced after {'creating' if created else 'updating'} Aliment: {instance.nom}")
    except Exception as e:
        logger.error(f"Failed to sync RDF after Aliment save: {e}")

@receiver(post_delete, sender='AlimentationNutrition.Aliment')
def sync_aliment_on_delete(sender, instance, **kwargs):
    """Auto-sync RDF when Aliment is deleted"""
    try:
        call_command('sync_django_to_rdf')
        logger.info(f"RDF synced after deleting Aliment: {instance.nom}")
    except Exception as e:
        logger.error(f"Failed to sync RDF after Aliment delete: {e}")
