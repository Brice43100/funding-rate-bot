"""
Input validation utilities for database operations.
Provides type checking and sanitization for trading bot data.
"""

from typing import Any, Union
import re


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class InputValidator:
    """Validates and sanitizes input data before database operations."""
    
    # Regex patterns
    PAIR_PATTERN = re.compile(r'^[A-Z]{3,10}(-[A-Z]{3,10})?$')  # e.g., BTC-USD, ETHUSD
    SIDE_PATTERN = re.compile(r'^(LONG|SHORT)$')
    STATUS_PATTERN = re.compile(r'^(OPEN|CLOSED|CANCELLED)$')
    
    # Limits
    MAX_PAIR_LENGTH = 20
    MAX_NOTES_LENGTH = 500
    MIN_PRICE = 0.00000001  # Minimum price (1 satoshi equivalent)
    MAX_PRICE = 1_000_000_000  # $1 billion max price
    MIN_SIZE = 0.01  # Minimum $0.01 position
    MAX_SIZE = 1_000_000  # Maximum $1M position
    MIN_FUNDING_RATE = -1.0  # -100% (extreme)
    MAX_FUNDING_RATE = 1.0   # +100% (extreme)
    
    @staticmethod
    def validate_pair(pair: str) -> str:
        """
        Validate trading pair format.
        
        Args:
            pair: Trading pair (e.g., 'BTC-USD')
            
        Returns:
            Validated pair string
            
        Raises:
            ValidationError: If pair is invalid
        """
        if not isinstance(pair, str):
            raise ValidationError(f"Pair must be string, got {type(pair).__name__}")
        
        pair = pair.strip().upper()
        
        if len(pair) > InputValidator.MAX_PAIR_LENGTH:
            raise ValidationError(f"Pair too long: {len(pair)} > {InputValidator.MAX_PAIR_LENGTH}")
        
        if not InputValidator.PAIR_PATTERN.match(pair):
            raise ValidationError(f"Invalid pair format: {pair}")
        
        return pair
    
    @staticmethod
    def validate_side(side: str) -> str:
        """
        Validate trade side.
        
        Args:
            side: Trade side ('LONG' or 'SHORT')
            
        Returns:
            Validated side string
            
        Raises:
            ValidationError: If side is invalid
        """
        if not isinstance(side, str):
            raise ValidationError(f"Side must be string, got {type(side).__name__}")
        
        side = side.strip().upper()
        
        if not InputValidator.SIDE_PATTERN.match(side):
            raise ValidationError(f"Side must be LONG or SHORT, got: {side}")
        
        return side
    
    @staticmethod
    def validate_status(status: str) -> str:
        """
        Validate trade status.
        
        Args:
            status: Trade status
            
        Returns:
            Validated status string
            
        Raises:
            ValidationError: If status is invalid
        """
        if not isinstance(status, str):
            raise ValidationError(f"Status must be string, got {type(status).__name__}")
        
        status = status.strip().upper()
        
        if not InputValidator.STATUS_PATTERN.match(status):
            raise ValidationError(f"Invalid status: {status}")
        
        return status
    
    @staticmethod
    def validate_price(price: Union[int, float], field_name: str = "price") -> float:
        """
        Validate price value.
        
        Args:
            price: Price value
            field_name: Name of the field (for error messages)
            
        Returns:
            Validated price as float
            
        Raises:
            ValidationError: If price is invalid
        """
        if not isinstance(price, (int, float)):
            raise ValidationError(f"{field_name} must be number, got {type(price).__name__}")
        
        if price <= 0:
            raise ValidationError(f"{field_name} must be positive, got: {price}")
        
        if price < InputValidator.MIN_PRICE:
            raise ValidationError(f"{field_name} too small: {price} < {InputValidator.MIN_PRICE}")
        
        if price > InputValidator.MAX_PRICE:
            raise ValidationError(f"{field_name} too large: {price} > {InputValidator.MAX_PRICE}")
        
        return float(price)
    
    @staticmethod
    def validate_size(size: Union[int, float]) -> float:
        """
        Validate position size.
        
        Args:
            size: Position size in USD
            
        Returns:
            Validated size as float
            
        Raises:
            ValidationError: If size is invalid
        """
        if not isinstance(size, (int, float)):
            raise ValidationError(f"Size must be number, got {type(size).__name__}")
        
        if size <= 0:
            raise ValidationError(f"Size must be positive, got: {size}")
        
        if size < InputValidator.MIN_SIZE:
            raise ValidationError(f"Size too small: {size} < {InputValidator.MIN_SIZE}")
        
        if size > InputValidator.MAX_SIZE:
            raise ValidationError(f"Size too large: {size} > {InputValidator.MAX_SIZE}")
        
        return float(size)
    
    @staticmethod
    def validate_funding_rate(rate: Union[int, float]) -> float:
        """
        Validate funding rate.
        
        Args:
            rate: Funding rate (decimal, e.g., 0.0001 = 0.01%)
            
        Returns:
            Validated rate as float
            
        Raises:
            ValidationError: If rate is invalid
        """
        if not isinstance(rate, (int, float)):
            raise ValidationError(f"Funding rate must be number, got {type(rate).__name__}")
        
        if rate < InputValidator.MIN_FUNDING_RATE:
            raise ValidationError(f"Funding rate too low: {rate} < {InputValidator.MIN_FUNDING_RATE}")
        
        if rate > InputValidator.MAX_FUNDING_RATE:
            raise ValidationError(f"Funding rate too high: {rate} > {InputValidator.MAX_FUNDING_RATE}")
        
        return float(rate)
    
    @staticmethod
    def validate_notes(notes: str) -> str:
        """
        Validate and sanitize notes field.
        
        Args:
            notes: Notes text
            
        Returns:
            Validated notes string
            
        Raises:
            ValidationError: If notes are invalid
        """
        if not isinstance(notes, str):
            raise ValidationError(f"Notes must be string, got {type(notes).__name__}")
        
        notes = notes.strip()
        
        if len(notes) > InputValidator.MAX_NOTES_LENGTH:
            raise ValidationError(f"Notes too long: {len(notes)} > {InputValidator.MAX_NOTES_LENGTH}")
        
        return notes
    
    @staticmethod
    def validate_limit(limit: int, max_limit: int = 1000) -> int:
        """
        Validate query limit parameter.
        
        Args:
            limit: Query limit
            max_limit: Maximum allowed limit
            
        Returns:
            Validated limit as int
            
        Raises:
            ValidationError: If limit is invalid
        """
        if not isinstance(limit, int):
            raise ValidationError(f"Limit must be integer, got {type(limit).__name__}")
        
        if limit <= 0:
            raise ValidationError(f"Limit must be positive, got: {limit}")
        
        if limit > max_limit:
            raise ValidationError(f"Limit too large: {limit} > {max_limit}")
        
        return limit
    
    @staticmethod
    def validate_trade_id(trade_id: int) -> int:
        """
        Validate trade ID.
        
        Args:
            trade_id: Trade ID
            
        Returns:
            Validated trade ID
            
        Raises:
            ValidationError: If trade_id is invalid
        """
        if not isinstance(trade_id, int):
            raise ValidationError(f"Trade ID must be integer, got {type(trade_id).__name__}")
        
        if trade_id <= 0:
            raise ValidationError(f"Trade ID must be positive, got: {trade_id}")
        
        return trade_id
