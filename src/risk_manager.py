from logger import logger

class RiskManager:
    """Gère les règles de risque — extensible sans toucher au core."""
    
    def __init__(self, max_position_size: float, stop_loss_threshold: float):
        self.max_position_size = max_position_size
        self.stop_loss_threshold = stop_loss_threshold
        logger.info(f"[OK] Risk Manager initialized - Max size: ${max_position_size:.2f}")

    def can_open_position(self, pair: str, funding_rate: float) -> bool:
        """
        Retourne True si on autorise l'ouverture d'une position.
        À étendre avec tes vraies règles (ex: max exposure, volatility filter...).
        """
        # Règle actuelle : toujours OK si funding_rate > seuil (déjà filtré avant)
        # → Tu peux ajouter ici : blacklist, cooldown, etc.
        return True

    def should_close_position(self, unrealized_pnl: float) -> bool:
        """Force la fermeture si perte > seuil."""
        return unrealized_pnl <= -self.stop_loss_threshold