"""
Persistent Memory & Knowledge Base Store for Multi-Agent AI System.
Stores trade history, agent decisions, inter-agent debate transcripts, and
learning reflections across sessions using JSON and SQLite persistence.
"""
# pyright: reportMissingImports=false, reportMissingModuleSource=false
import json
import os
import sqlite3
import datetime
import hashlib
import secrets
import re
from typing import Dict, Any, List, Optional, Tuple

try:
    from loguru import logger
except ImportError:
    import logging
    logger = logging.getLogger("memory_store")

MEMORY_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))
MEMORY_JSON_FILE = os.path.join(MEMORY_DIR, "memory_store.json")
SQLITE_DB_FILE = os.path.join(MEMORY_DIR, "market_memory.db")

def hash_password(password: str, salt: Optional[str] = None) -> str:
    """Hashes password with SHA-256 and unique salt."""
    if not salt:
        salt = secrets.token_hex(8)
    hashed = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}${hashed}"

def verify_password(password: str, stored_hash_str: str) -> bool:
    """Verifies candidate password against stored salt$hash or legacy plaintext."""
    if not stored_hash_str:
        return False
    if "$" in stored_hash_str:
        salt, expected_hash = stored_hash_str.split("$", 1)
        calc_hash = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
        return secrets.compare_digest(calc_hash, expected_hash)
    else:
        # Backward compatibility for plain seed passwords
        return password.strip() == stored_hash_str.strip()

def validate_password_strength(password: str) -> Tuple[bool, str]:
    """Validates institutional password complexity (min 6 chars, alphanumeric)."""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if not re.search(r"[A-Za-z]", password):
        return False, "Password must contain at least one alphabetic letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one number."
    return True, "Password meets security standards."

class PersistentMemoryStore:
    def __init__(self):
        try:
            os.makedirs(MEMORY_DIR, exist_ok=True)
            self._init_db()
            self._init_json()
        except Exception as e:
            logger.error(f"Failed to initialize memory directories/db: {e}")
        
    def _init_db(self):
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS trade_decisions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT,
                        symbol TEXT,
                        action TEXT,
                        confidence REAL,
                        recommended_capital REAL,
                        stop_loss REAL,
                        target_price REAL,
                        thesis_summary TEXT,
                        learning_note TEXT
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS market_lessons (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT,
                        symbol TEXT,
                        category TEXT,
                        lesson TEXT,
                        source_agent TEXT
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS user_accounts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        email TEXT UNIQUE NOT NULL,
                        username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL,
                        full_name TEXT NOT NULL,
                        role TEXT NOT NULL,
                        tier TEXT NOT NULL,
                        balance_bdt REAL DEFAULT 500000.0,
                        created_at TEXT,
                        last_login TEXT
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS user_work_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_email TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        action_type TEXT NOT NULL,
                        target_ticker TEXT,
                        action_title TEXT NOT NULL,
                        details TEXT,
                        result_verdict TEXT,
                        capital_allocated REAL DEFAULT 0.0,
                        status TEXT DEFAULT 'COMPLETED'
                    )
                """)
                
                # Seed default demo accounts if not present
                cursor.execute("SELECT COUNT(*) FROM user_accounts")
                if cursor.fetchone()[0] == 0:
                    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    demo_users = [
                        ("adnan@dse.com.bd", "adnan", "demo123", "Adnan Ahamed", "Lead Quant Trader", "VIP Institutional Pro", 1000000.0, now_str, now_str),
                        ("trader@dse.com.bd", "dsetrader", "demo123", "DSE Institutional Trader", "Portfolio Manager", "Institutional Suite", 500000.0, now_str, now_str),
                        ("investor@gmail.com", "retailinvestor", "demo123", "Sharif Hossain", "Retail Investor", "Standard Trader", 250000.0, now_str, now_str)
                    ]
                    cursor.executemany("""
                        INSERT OR IGNORE INTO user_accounts 
                        (email, username, password, full_name, role, tier, balance_bdt, created_at, last_login)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, demo_users)

                    # Seed initial work history for adnan@dse.com.bd
                    initial_logs = [
                        ("adnan@dse.com.bd", (datetime.datetime.now() - datetime.timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"), "Multi-Agent Analysis", "SQURPHARMA", "Multi-Agent Evaluation of SQURPHARMA", "Ran full 9-agent LangGraph analysis on Square Pharmaceuticals", "HOLD / MONITOR (69.5%)", 100000.0, "COMPLETED"),
                        ("adnan@dse.com.bd", (datetime.datetime.now() - datetime.timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S"), "Trade Execution", "GP", "Order Dispatched: BUY GP", "Dispatched Kelly criterion position sizing of 400 shares for Grameenphone", "BUY ORDER DISPATCHED", 96800.0, "APPROVED"),
                        ("adnan@dse.com.bd", (datetime.datetime.now() - datetime.timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"), "AI Committee Chat", "BATBC", "AI Discussion Query: BATBC", "Consulted Bear Analyst on British American Tobacco excise tax risks", "Bear Thesis Evaluated", 0.0, "COMPLETED"),
                        ("adnan@dse.com.bd", (datetime.datetime.now() - datetime.timedelta(days=1, hours=4)).strftime("%Y-%m-%d %H:%M:%S"), "Dividend Screener", "MARKET-WIDE", "Market Dividend Scan", "Screened 10 DSE high-yield instruments against NOCFPS cash conversion", "Yield Rating Generated", 0.0, "COMPLETED"),
                        ("adnan@dse.com.bd", (datetime.datetime.now() - datetime.timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S"), "Risk Configuration", "SYSTEM", "Saved Risk & Leverage Parameters", "Updated maximum single-stock allocation cap to 20% and enabled floor protection", "Settings Persisted", 0.0, "SUCCESS")
                    ]
                    cursor.executemany("""
                        INSERT INTO user_work_history 
                        (user_email, timestamp, action_type, target_ticker, action_title, details, result_verdict, capital_allocated, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, initial_logs)
                
                conn.commit()
        except Exception as e:
            logger.warning(f"SQLite initialization note: {e}")

    def _init_json(self):
        if not os.path.exists(MEMORY_JSON_FILE) or os.path.getsize(MEMORY_JSON_FILE) == 0:
            initial_data = {
                "system_initialized": datetime.datetime.now().isoformat(),
                "total_analyses_conducted": 0,
                "institutional_rules": [
                    "Never allocate > 20% portfolio in a single DSE stock.",
                    "Avoid Z-Category stocks exhibiting volume spikes without PSI disclosures.",
                    "Verify NOCFPS vs reported EPS to filter out paper accounting profits.",
                    "Maintain minimum 5% buffer from Floor Price to prevent liquidity lock-in."
                ],
                "trade_logs": [],
                "past_reflections": [
                    {
                        "symbol": "FUWANGFOOD",
                        "date": "2026-08-10",
                        "lesson": "High social rumor volume triggered speculative rally without earnings support. High pump risk."
                    },
                    {
                        "symbol": "SQURPHARMA",
                        "date": "2026-08-15",
                        "lesson": "Consistent 100%+ cash conversion and high export growth creates strong defensive floor."
                    }
                ]
            }
            try:
                with open(MEMORY_JSON_FILE, "w", encoding="utf-8") as f:
                    json.dump(initial_data, f, indent=2, ensure_ascii=False)
            except Exception as e:
                logger.error(f"Error initializing memory JSON file: {e}")

    def save_analysis_session(
        self,
        symbol: str,
        action: str,
        confidence: float,
        capital: float,
        stop_loss: float,
        target_price: float,
        thesis: str,
        reflection: str
    ):
        """Saves session execution and lessons to both SQLite and JSON store."""
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # SQLite
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO trade_decisions 
                    (timestamp, symbol, action, confidence, recommended_capital, stop_loss, target_price, thesis_summary, learning_note)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    now_str, 
                    str(symbol).upper(), 
                    str(action), 
                    float(confidence or 0.0), 
                    float(capital or 0.0), 
                    float(stop_loss or 0.0), 
                    float(target_price or 0.0), 
                    str(thesis or ""), 
                    str(reflection or "")
                ))
                
                cursor.execute("""
                    INSERT INTO market_lessons (timestamp, symbol, category, lesson, source_agent)
                    VALUES (?, ?, ?, ?, ?)
                """, (now_str, str(symbol).upper(), "ANALYSIS", str(reflection or ""), "LearningAgent"))
                conn.commit()
        except Exception as e:
            logger.warning(f"SQLite save warning: {e}")
            
        # JSON
        try:
            data = self.get_all_memory()
            if "total_analyses_conducted" not in data:
                data["total_analyses_conducted"] = 0
            data["total_analyses_conducted"] += 1
            
            if "trade_logs" not in data or not isinstance(data["trade_logs"], list):
                data["trade_logs"] = []
            if "past_reflections" not in data or not isinstance(data["past_reflections"], list):
                data["past_reflections"] = []
                
            data["trade_logs"].append({
                "timestamp": now_str,
                "symbol": symbol.upper(),
                "action": action,
                "confidence": confidence,
                "capital": capital,
                "stop_loss": stop_loss,
                "target_price": target_price,
                "thesis": thesis
            })
            data["past_reflections"].append({
                "symbol": symbol.upper(),
                "date": now_str[:10],
                "lesson": reflection
            })
            
            with open(MEMORY_JSON_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving to JSON memory: {e}")

    def query_lessons(self, symbol: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieves lessons learned for a symbol or all symbols."""
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                if symbol:
                    cursor.execute("SELECT * FROM market_lessons WHERE symbol = ? ORDER BY id DESC LIMIT 10", (symbol.upper(),))
                else:
                    cursor.execute("SELECT * FROM market_lessons ORDER BY id DESC LIMIT 20")
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception:
            # Fallback to JSON
            all_mem = self.get_all_memory()
            refs = all_mem.get("past_reflections", [])
            if symbol:
                refs = [r for r in refs if r.get("symbol") == symbol.upper()]
    def get_all_memory(self) -> Dict[str, Any]:
        """Returns full JSON memory contents."""
        try:
            if os.path.exists(MEMORY_JSON_FILE):
                with open(MEMORY_JSON_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
            
        self._init_json()
        try:
            with open(MEMORY_JSON_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {
                "total_analyses_conducted": 0,
                "institutional_rules": [
                    "Never allocate > 20% portfolio in a single DSE stock.",
                    "Maintain minimum 5% buffer from Floor Price."
                ],
                "trade_logs": [],
                "past_reflections": []
            }

    def authenticate_user(self, email_or_username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticates user with cryptographic password verification and upgrades plaintext hashes."""
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM user_accounts 
                    WHERE LOWER(email) = LOWER(?) OR LOWER(username) = LOWER(?)
                """, (email_or_username.strip(), email_or_username.strip()))
                row = cursor.fetchone()
                if row:
                    user_dict = dict(row)
                    stored_pw = user_dict.get("password", "")
                    if verify_password(password, stored_pw):
                        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        
                        # If stored password was plain text, upgrade to secure hashed password in DB
                        if "$" not in stored_pw:
                            new_hashed = hash_password(password)
                            cursor.execute("UPDATE user_accounts SET password = ?, last_login = ? WHERE id = ?", (new_hashed, now_str, user_dict["id"]))
                        else:
                            cursor.execute("UPDATE user_accounts SET last_login = ? WHERE id = ?", (now_str, user_dict["id"]))
                            
                        conn.commit()
                        user_dict["last_login"] = now_str
                        return user_dict
                return None
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return None

    def register_user(
        self,
        email: str,
        username: str,
        password: str,
        full_name: str,
        role: str = "Institutional Trader",
        tier: str = "Standard VIP",
        balance_bdt: float = 500000.0
    ) -> Dict[str, Any]:
        """Registers a new user account with cryptographic salted hashing."""
        is_valid, msg = validate_password_strength(password)
        if not is_valid:
            return {"success": False, "error": msg}

        if "@" not in email or "." not in email:
            return {"success": False, "error": "Invalid email address format."}

        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hashed_pw = hash_password(password)
        
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO user_accounts 
                    (email, username, password, full_name, role, tier, balance_bdt, created_at, last_login)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    email.strip().lower(),
                    username.strip().lower(),
                    hashed_pw,
                    full_name.strip(),
                    role.strip(),
                    tier.strip(),
                    float(balance_bdt or 500000.0),
                    now_str,
                    now_str
                ))
                conn.commit()
                return {
                    "success": True,
                    "user": {
                        "email": email.strip().lower(),
                        "username": username.strip().lower(),
                        "full_name": full_name.strip(),
                        "role": role.strip(),
                        "tier": tier.strip(),
                        "balance_bdt": float(balance_bdt),
                        "created_at": now_str,
                        "last_login": now_str
                    }
                }
        except sqlite3.IntegrityError:
            return {"success": False, "error": "An account with this Email or Username already exists!"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def change_user_password(self, email: str, old_password: str, new_password: str) -> Dict[str, Any]:
        """Changes password for an existing user after verifying current password."""
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM user_accounts WHERE LOWER(email) = LOWER(?)", (email.strip(),))
                row = cursor.fetchone()
                if not row:
                    return {"success": False, "error": "User account not found."}
                
                stored_pw = dict(row).get("password", "")
                if not verify_password(old_password, stored_pw):
                    return {"success": False, "error": "Current password is incorrect."}
                
                is_valid, msg = validate_password_strength(new_password)
                if not is_valid:
                    return {"success": False, "error": msg}
                
                new_hash = hash_password(new_password)
                cursor.execute("UPDATE user_accounts SET password = ? WHERE LOWER(email) = LOWER(?)", (new_hash, email.strip()))
                conn.commit()
                return {"success": True, "message": "Password changed successfully."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_user_profile(self, email: str) -> Optional[Dict[str, Any]]:
        """Fetches full profile information for a user."""
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM user_accounts WHERE LOWER(email) = LOWER(?)", (email.strip(),))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Error fetching profile: {e}")
            return None

    def update_user_balance(self, email: str, new_balance_bdt: float) -> bool:
        """Updates portfolio balance for a user."""
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE user_accounts SET balance_bdt = ? WHERE LOWER(email) = LOWER(?)", (float(new_balance_bdt), email.strip()))
                conn.commit()
                return True
        except Exception:
            return False

    def log_user_activity(
        self,
        user_email: str,
        action_type: str,
        target_ticker: str,
        action_title: str,
        details: str = "",
        result_verdict: str = "",
        capital_allocated: float = 0.0,
        status: str = "COMPLETED"
    ):
        """Logs a concrete action taken by the user to the persistent SQLite work history table."""
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO user_work_history 
                    (user_email, timestamp, action_type, target_ticker, action_title, details, result_verdict, capital_allocated, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_email.strip().lower(),
                    now_str,
                    action_type.strip(),
                    (target_ticker or "").strip().upper(),
                    action_title.strip(),
                    details.strip(),
                    result_verdict.strip(),
                    float(capital_allocated or 0.0),
                    status.strip().upper()
                ))
                conn.commit()
        except Exception as e:
            logger.warning(f"Failed to log user activity: {e}")

    def get_user_work_history(
        self,
        user_email: Optional[str] = None,
        action_type: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Retrieves chronological activity and work history logs."""
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                query = "SELECT * FROM user_work_history WHERE 1=1"
                params = []
                if user_email:
                    query += " AND LOWER(user_email) = LOWER(?)"
                    params.append(user_email.strip())
                if action_type and action_type.upper() != "ALL":
                    query += " AND action_type = ?"
                    params.append(action_type.strip())
                query += " ORDER BY id DESC LIMIT ?"
                params.append(int(limit))
                
                cursor.execute(query, tuple(params))
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Error fetching user work history: {e}")
            return []

    def clear_user_work_history(self, user_email: str) -> bool:
        """Clears activity logs for a specific user."""
        try:
            with sqlite3.connect(SQLITE_DB_FILE) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM user_work_history WHERE LOWER(user_email) = LOWER(?)", (user_email.strip(),))
                conn.commit()
                return True
        except Exception:
            return False

memory_store = PersistentMemoryStore()
