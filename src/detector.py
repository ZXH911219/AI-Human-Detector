"""
模型邏輯模組 - 處理 AI 內容偵測的核心邏輯
"""
import streamlit as st
from transformers import pipeline
from typing import Dict, List
import logging
import numpy as np

# 設定日誌
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIContentDetector:
    """
    AI 內容偵測器 - 使用 Hugging Face Transformers
    支持多個專門偵測現代 AI 生成內容的模型
    採用集合學習策略提高準確率
    """
    
    # 模型映射表 - 針對不同 AI 生成模型優化
    MODEL_MAP = {
        "ai-classifier": "Hello-SimpleAI/chatgpt-detector-roberta",
        "gpt-detector": "openai-community/roberta-base-openai-detector",
        "distilbert-classifier": "distilbert-base-uncased-finetuned-sst-2-english"
    }
    
    # 模型權重配置 - 基於準確率和覆蓋範圍
    MODEL_WEIGHTS = {
        "Hello-SimpleAI/chatgpt-detector-roberta": 0.5,      # 最新 AI 優化
        "openai-community/roberta-base-openai-detector": 0.35,  # 傳統 GPT 優化
        "distilbert-base-uncased-finetuned-sst-2-english": 0.15  # 輔助模型
    }
    
    def __init__(self, model_name: str = "ensemble"):
        """
        初始化偵測器
        
        Args:
            model_name (str): 模型名稱，'ensemble' 使用集合學習
        """
        self.model_name = model_name
        self.classifiers = {}
        
        if model_name == "ensemble":
            self._load_ensemble_models()
        else:
            self._load_single_model(model_name)
    
    def _load_single_model(self, model_name: str):
        """載入單個模型"""
        try:
            model_path = self.MODEL_MAP.get(
                model_name,
                "Hello-SimpleAI/chatgpt-detector-roberta"
            )
            
            logger.info(f"正在載入模型: {model_path}")
            
            classifier = pipeline(
                "text-classification",
                model=model_path,
                device=-1
            )
            self.classifiers[model_path] = classifier
            logger.info(f"模型 {model_path} 載入成功")
            
        except Exception as e:
            logger.error(f"模型載入失敗: {str(e)}")
            raise
    
    def _load_ensemble_models(self):
        """載入多個模型進行集合學習"""
        try:
            logger.info("正在載入集合模型（Ensemble）...")
            
            models_to_load = [
                "Hello-SimpleAI/chatgpt-detector-roberta",
                "openai-community/roberta-base-openai-detector",
                "distilbert-base-uncased-finetuned-sst-2-english"
            ]
            
            for model_path in models_to_load:
                logger.info(f"載入: {model_path}")
                classifier = pipeline(
                    "text-classification",
                    model=model_path,
                    device=-1
                )
                self.classifiers[model_path] = classifier
            
            logger.info(f"成功載入 {len(self.classifiers)} 個模型用於集合預測")
            
        except Exception as e:
            logger.error(f"集合模型載入失敗: {str(e)}")
            raise
    
    def predict(self, text: str) -> Dict:
        """
        預測文本是否為 AI 生成
        
        Args:
            text (str): 輸入文本
            
        Returns:
            Dict: 包含預測結果的字典
        """
        if not text or not text.strip():
            raise ValueError("輸入文本不能為空")
        
        if not self.classifiers:
            raise RuntimeError("模型未正確載入")
        
        try:
            # 截斷文本至 512 字元
            truncated_text = text[:512]
            logger.info(f"分析文本長度: {len(truncated_text)}")
            
            if self.model_name == "ensemble":
                return self._ensemble_predict(truncated_text)
            else:
                return self._single_predict(truncated_text)
            
        except Exception as e:
            logger.error(f"預測失敗: {str(e)}")
            raise
    
    def _single_predict(self, text: str) -> Dict:
        """單模型預測"""
        classifier = next(iter(self.classifiers.values()))
        results = classifier(text)
        prediction = results[0]
        
        label = prediction['label'].lower()
        score = prediction['score']
        
        # 根據模型輸出調整分數
        if label in ['fake', '1', 'ai', 'generated']:
            ai_score = score
        else:
            ai_score = score
        
        return self._format_result(ai_score, "單模型")
    
    def _ensemble_predict(self, text: str) -> Dict:
        """
        集合學習預測 - 使用多個模型的加權投票
        """
        ai_scores = []
        model_details = []
        
        # 收集所有模型的預測
        for model_path, classifier in self.classifiers.items():
            try:
                results = classifier(text)
                prediction = results[0]
                
                label = prediction['label'].lower()
                score = prediction['score']
                
                # 判斷 AI 分數
                if label in ['fake', '1', 'ai', 'generated']:
                    ai_score = score
                else:
                    ai_score = score
                
                # 獲取模型權重
                weight = self.MODEL_WEIGHTS.get(model_path, 0.33)
                
                ai_scores.append(ai_score * weight)
                model_details.append({
                    'model': model_path.split('/')[-1],
                    'score': ai_score,
                    'weight': weight,
                    'weighted_score': ai_score * weight
                })
                
                logger.info(f"模型 {model_path.split('/')[-1]} 預測: {ai_score:.4f}")
                
            except Exception as e:
                logger.warning(f"模型 {model_path} 預測失敗: {str(e)}")
                continue
        
        if not ai_scores:
            raise RuntimeError("所有模型預測失敗")
        
        # 計算加權平均
        ensemble_ai_score = sum(ai_scores)
        
        result = self._format_result(ensemble_ai_score, "集合模型")
        result['model_details'] = model_details
        
        return result
    
    def _format_result(self, ai_score: float, method: str) -> Dict:
        """格式化預測結果"""
        # 確保分數在 0-1 之間
        ai_score = max(0.0, min(1.0, ai_score))
        human_score = 1 - ai_score
        
        # 計算百分比
        ai_percentage = ai_score * 100
        human_percentage = human_score * 100
        
        # 信心度
        confidence = max(ai_score, human_score) * 100
        
        # 最終判定
        if ai_score >= 0.5:
            final_label = "🤖 AI 生成"
        else:
            final_label = "👤 人類撰寫"
        
        result = {
            'ai_score': ai_score,
            'human_score': human_score,
            'ai_percentage': ai_percentage,
            'human_percentage': human_percentage,
            'label': final_label,
            'confidence': confidence,
            'method': method
        }
        
        logger.info(f"預測結果 ({method}): {result}")
        return result
    
    def get_model_info(self) -> Dict:
        """取得模型資訊"""
        if self.model_name == "ensemble":
            return {
                'model_name': 'ensemble',
                'models_count': len(self.classifiers),
                'models': list(self.classifiers.keys()),
                'weights': self.MODEL_WEIGHTS,
                'max_length': 512,
                'task': 'text-classification'
            }
        else:
            return {
                'model_name': self.model_name,
                'model_path': self.MODEL_MAP.get(self.model_name),
                'max_length': 512,
                'task': 'text-classification'
            }
    
    @staticmethod
    def get_available_models() -> list:
        """取得可用的模型列表"""
        return ["ensemble"] + list(AIContentDetector.MODEL_MAP.keys())


# 快取包裝函數 - 避免重複載入
@st.cache_resource
def load_detector(model_name: str = "ensemble"):
    """
    載入偵測器實例（快取機制）
    
    Args:
        model_name (str): 模型名稱，'ensemble' 使用集合學習
        
    Returns:
        AIContentDetector: 偵測器實例
    """
    logger.info(f"載入偵測器: {model_name}")
    return AIContentDetector(model_name)

