# app/ui/components/mobile_components.py
"""
Mobile-first UI components for domain reseller application.
Responsive React-style components optimized for mobile and desktop interfaces.
"""

from flask import render_template_string
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import json

class ComponentSize(Enum):
    """Component size variants."""
    SMALL = "sm"
    MEDIUM = "md"
    LARGE = "lg"
    EXTRA_LARGE = "xl"

class ComponentVariant(Enum):
    """Component style variants."""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    SUCCESS = "success"
    WARNING = "warning"
    DANGER = "danger"
    INFO = "info"

@dataclass
class ComponentProps:
    """Base component properties."""
    id: Optional[str] = None
    class_name: Optional[str] = None
    style: Optional[Dict[str, str]] = None
    data_attributes: Optional[Dict[str, str]] = None

class MobileCard:
    """Mobile-optimized card component."""
    
    @staticmethod
    def render(title: str, content: str, props: ComponentProps = None, 
               actions: List[Dict[str, str]] = None, image_url: str = None) -> str:
        """Render mobile card component."""
        props = props or ComponentProps()
        actions = actions or []
        
        template = """
        <div class="mobile-card {{ class_name }}" 
             {% if id %}id="{{ id }}"{% endif %}
             {% for key, value in data_attributes.items() %}data-{{ key }}="{{ value }}"{% endfor %}>
            
            {% if image_url %}
            <div class="mobile-card__image">
                <img src="{{ image_url }}" alt="{{ title }}" loading="lazy">
            </div>
            {% endif %}
            
            <div class="mobile-card__content">
                <h3 class="mobile-card__title">{{ title }}</h3>
                <div class="mobile-card__body">{{ content | safe }}</div>
            </div>
            
            {% if actions %}
            <div class="mobile-card__actions">
                {% for action in actions %}
                <button class="btn btn--{{ action.variant or 'primary' }} btn--{{ action.size or 'md' }}"
                        {% if action.onclick %}onclick="{{ action.onclick }}"{% endif %}
                        {% if action.disabled %}disabled{% endif %}>
                    {{ action.label }}
                </button>
                {% endfor %}
            </div>
            {% endif %}
        </div>
        
        <style>
        .mobile-card {
            background: white;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
            margin-bottom: 16px;
            overflow: hidden;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        
        .mobile-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
        }
        
        .mobile-card__image {
            width: 100%;
            height: 200px;
            overflow: hidden;
        }
        
        .mobile-card__image img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        
        .mobile-card__content {
            padding: 16px;
        }
        
        .mobile-card__title {
            font-size: 18px;
            font-weight: 600;
            margin: 0 0 8px 0;
            color: #1a1a1a;
        }
        
        .mobile-card__body {
            font-size: 14px;
            line-height: 1.5;
            color: #666;
            margin-bottom: 16px;
        }
        
        .mobile-card__actions {
            padding: 0 16px 16px 16px;
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }
        
        @media (max-width: 768px) {
            .mobile-card {
                margin-bottom: 12px;
                border-radius: 8px;
            }
            
            .mobile-card__content {
                padding: 12px;
            }
            
            .mobile-card__title {
                font-size: 16px;
            }
            
            .mobile-card__actions {
                padding: 0 12px 12px 12px;
            }
        }
        </style>
        """
        
        return render_template_string(template, 
                                    title=title, 
                                    content=content,
                                    image_url=image_url,
                                    actions=actions,
                                    id=props.id,
                                    class_name=props.class_name or '',
                                    data_attributes=props.data_attributes or {})

class MobileButton:
    """Mobile-optimized button component."""
    
    @staticmethod
    def render(label: str, variant: ComponentVariant = ComponentVariant.PRIMARY,
               size: ComponentSize = ComponentSize.MEDIUM, props: ComponentProps = None,
               onclick: str = None, disabled: bool = False, icon: str = None) -> str:
        """Render mobile button component."""
        props = props or ComponentProps()
        
        template = """
        <button class="btn btn--{{ variant.value }} btn--{{ size.value }} {{ class_name }}"
                {% if id %}id="{{ id }}"{% endif %}
                {% if onclick %}onclick="{{ onclick }}"{% endif %}
                {% if disabled %}disabled{% endif %}
                {% for key, value in data_attributes.items() %}data-{{ key }}="{{ value }}"{% endfor %}>
            
            {% if icon %}
            <i class="btn__icon {{ icon }}"></i>
            {% endif %}
            
            <span class="btn__label">{{ label }}</span>
        </button>
        
        <style>
        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            border: none;
            border-radius: 8px;
            font-weight: 500;
            text-decoration: none;
            cursor: pointer;
            transition: all 0.2s ease;
            touch-action: manipulation;
            user-select: none;
            min-height: 44px; /* iOS touch target */
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        
        /* Sizes */
        .btn--sm {
            padding: 8px 16px;
            font-size: 14px;
            min-height: 36px;
        }
        
        .btn--md {
            padding: 12px 24px;
            font-size: 16px;
        }
        
        .btn--lg {
            padding: 16px 32px;
            font-size: 18px;
            min-height: 52px;
        }
        
        .btn--xl {
            padding: 20px 40px;
            font-size: 20px;
            min-height: 60px;
        }
        
        /* Variants */
        .btn--primary {
            background: #007bff;
            color: white;
        }
        
        .btn--primary:hover:not(:disabled) {
            background: #0056b3;
        }
        
        .btn--secondary {
            background: #6c757d;
            color: white;
        }
        
        .btn--secondary:hover:not(:disabled) {
            background: #545b62;
        }
        
        .btn--success {
            background: #28a745;
            color: white;
        }
        
        .btn--success:hover:not(:disabled) {
            background: #1e7e34;
        }
        
        .btn--warning {
            background: #ffc107;
            color: #212529;
        }
        
        .btn--warning:hover:not(:disabled) {
            background: #e0a800;
        }
        
        .btn--danger {
            background: #dc3545;
            color: white;
        }
        
        .btn--danger:hover:not(:disabled) {
            background: #c82333;
        }
        
        .btn--info {
            background: #17a2b8;
            color: white;
        }
        
        .btn--info:hover:not(:disabled) {
            background: #138496;
        }
        
        @media (max-width: 768px) {
            .btn {
                width: 100%;
                justify-content: center;
            }
            
            .btn--sm {
                padding: 10px 16px;
            }
            
            .btn--md {
                padding: 14px 24px;
            }
        }
        </style>
        """
        
        return render_template_string(template,
                                    label=label,
                                    variant=variant,
                                    size=size,
                                    onclick=onclick,
                                    disabled=disabled,
                                    icon=icon,
                                    id=props.id,
                                    class_name=props.class_name or '',
                                    data_attributes=props.data_attributes or {})

class MobileList:
    """Mobile-optimized list component."""
    
    @staticmethod
    def render(items: List[Dict[str, Any]], props: ComponentProps = None,
               item_template: str = None, empty_message: str = "No items found") -> str:
        """Render mobile list component."""
        props = props or ComponentProps()
        
        template = """
        <div class="mobile-list {{ class_name }}"
             {% if id %}id="{{ id }}"{% endif %}
             {% for key, value in data_attributes.items() %}data-{{ key }}="{{ value }}"{% endfor %}>
            
            {% if items %}
                {% for item in items %}
                <div class="mobile-list__item" data-index="{{ loop.index0 }}">
                    {% if item_template %}
                        {{ item_template | safe }}
                    {% else %}
                        <div class="mobile-list__item-content">
                            {% if item.image %}
                            <div class="mobile-list__item-image">
                                <img src="{{ item.image }}" alt="{{ item.title or 'Item' }}" loading="lazy">
                            </div>
                            {% endif %}
                            
                            <div class="mobile-list__item-body">
                                {% if item.title %}
                                <h4 class="mobile-list__item-title">{{ item.title }}</h4>
                                {% endif %}
                                
                                {% if item.subtitle %}
                                <p class="mobile-list__item-subtitle">{{ item.subtitle }}</p>
                                {% endif %}
                                
                                {% if item.description %}
                                <p class="mobile-list__item-description">{{ item.description }}</p>
                                {% endif %}
                            </div>
                            
                            {% if item.actions %}
                            <div class="mobile-list__item-actions">
                                {% for action in item.actions %}
                                <button class="btn btn--sm btn--{{ action.variant or 'primary' }}"
                                        {% if action.onclick %}onclick="{{ action.onclick }}"{% endif %}>
                                    {{ action.label }}
                                </button>
                                {% endfor %}
                            </div>
                            {% endif %}
                        </div>
                    {% endif %}
                </div>
                {% endfor %}
            {% else %}
                <div class="mobile-list__empty">
                    <p>{{ empty_message }}</p>
                </div>
            {% endif %}
        </div>
        
        <style>
        .mobile-list {
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        .mobile-list__item {
            border-bottom: 1px solid #f0f0f0;
            transition: background-color 0.2s ease;
        }
        
        .mobile-list__item:last-child {
            border-bottom: none;
        }
        
        .mobile-list__item:hover {
            background-color: #f8f9fa;
        }
        
        .mobile-list__item-content {
            display: flex;
            align-items: center;
            padding: 16px;
            gap: 12px;
        }
        
        .mobile-list__item-image {
            flex-shrink: 0;
            width: 48px;
            height: 48px;
            border-radius: 8px;
            overflow: hidden;
        }
        
        .mobile-list__item-image img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        
        .mobile-list__item-body {
            flex: 1;
            min-width: 0;
        }
        
        .mobile-list__item-title {
            font-size: 16px;
            font-weight: 600;
            margin: 0 0 4px 0;
            color: #1a1a1a;
        }
        
        .mobile-list__item-subtitle {
            font-size: 14px;
            color: #666;
            margin: 0 0 4px 0;
        }
        
        .mobile-list__item-description {
            font-size: 12px;
            color: #999;
            margin: 0;
            line-height: 1.4;
        }
        
        .mobile-list__item-actions {
            flex-shrink: 0;
            display: flex;
            gap: 8px;
        }
        
        .mobile-list__empty {
            padding: 32px 16px;
            text-align: center;
            color: #666;
        }
        
        @media (max-width: 768px) {
            .mobile-list {
                border-radius: 8px;
            }
            
            .mobile-list__item-content {
                padding: 12px;
                gap: 8px;
            }
            
            .mobile-list__item-image {
                width: 40px;
                height: 40px;
            }
            
            .mobile-list__item-title {
                font-size: 14px;
            }
            
            .mobile-list__item-subtitle {
                font-size: 12px;
            }
            
            .mobile-list__item-actions {
                flex-direction: column;
                gap: 4px;
            }
        }
        </style>
        """
        
        return render_template_string(template,
                                    items=items,
                                    item_template=item_template,
                                    empty_message=empty_message,
                                    id=props.id,
                                    class_name=props.class_name or '',
                                    data_attributes=props.data_attributes or {})

class MobileModal:
    """Mobile-optimized modal component."""
    
    @staticmethod
    def render(title: str, content: str, modal_id: str, props: ComponentProps = None,
               size: ComponentSize = ComponentSize.MEDIUM, closable: bool = True,
               actions: List[Dict[str, str]] = None) -> str:
        """Render mobile modal component."""
        props = props or ComponentProps()
        actions = actions or []
        
        template = """
        <div class="mobile-modal mobile-modal--{{ size.value }} {{ class_name }}" 
             id="{{ modal_id }}"
             {% for key, value in data_attributes.items() %}data-{{ key }}="{{ value }}"{% endfor %}>
            
            <div class="mobile-modal__backdrop" onclick="closeModal('{{ modal_id }}')"></div>
            
            <div class="mobile-modal__container">
                <div class="mobile-modal__header">
                    <h3 class="mobile-modal__title">{{ title }}</h3>
                    {% if closable %}
                    <button class="mobile-modal__close" onclick="closeModal('{{ modal_id }}')" aria-label="Close">
                        <span>&times;</span>
                    </button>
                    {% endif %}
                </div>
                
                <div class="mobile-modal__body">
                    {{ content | safe }}
                </div>
                
                {% if actions %}
                <div class="mobile-modal__footer">
                    {% for action in actions %}
                    <button class="btn btn--{{ action.variant or 'primary' }} btn--{{ action.size or 'md' }}"
                            {% if action.onclick %}onclick="{{ action.onclick }}"{% endif %}
                            {% if action.disabled %}disabled{% endif %}>
                        {{ action.label }}
                    </button>
                    {% endfor %}
                </div>
                {% endif %}
            </div>
        </div>
        
        <style>
        .mobile-modal {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: 1000;
            display: none;
            align-items: center;
            justify-content: center;
            padding: 16px;
        }
        
        .mobile-modal.active {
            display: flex;
        }
        
        .mobile-modal__backdrop {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(4px);
        }
        
        .mobile-modal__container {
            position: relative;
            background: white;
            border-radius: 12px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
            max-height: 90vh;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            animation: modalSlideIn 0.3s ease;
        }
        
        @keyframes modalSlideIn {
            from {
                opacity: 0;
                transform: translateY(20px) scale(0.95);
            }
            to {
                opacity: 1;
                transform: translateY(0) scale(1);
            }
        }
        
        .mobile-modal--sm .mobile-modal__container {
            width: 100%;
            max-width: 400px;
        }
        
        .mobile-modal--md .mobile-modal__container {
            width: 100%;
            max-width: 600px;
        }
        
        .mobile-modal--lg .mobile-modal__container {
            width: 100%;
            max-width: 800px;
        }
        
        .mobile-modal--xl .mobile-modal__container {
            width: 100%;
            max-width: 1000px;
        }
        
        .mobile-modal__header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 20px;
            border-bottom: 1px solid #e9ecef;
        }
        
        .mobile-modal__title {
            font-size: 20px;
            font-weight: 600;
            margin: 0;
            color: #1a1a1a;
        }
        
        .mobile-modal__close {
            background: none;
            border: none;
            font-size: 24px;
            cursor: pointer;
            padding: 4px;
            color: #666;
            border-radius: 4px;
            transition: background-color 0.2s ease;
        }
        
        .mobile-modal__close:hover {
            background-color: #f8f9fa;
        }
        
        .mobile-modal__body {
            flex: 1;
            padding: 20px;
            overflow-y: auto;
        }
        
        .mobile-modal__footer {
            padding: 20px;
            border-top: 1px solid #e9ecef;
            display: flex;
            gap: 12px;
            justify-content: flex-end;
        }
        
        @media (max-width: 768px) {
            .mobile-modal {
                padding: 8px;
                align-items: flex-end;
            }
            
            .mobile-modal__container {
                width: 100%;
                max-width: none !important;
                border-radius: 12px 12px 0 0;
                max-height: 95vh;
            }
            
            .mobile-modal__header {
                padding: 16px;
            }
            
            .mobile-modal__title {
                font-size: 18px;
            }
            
            .mobile-modal__body {
                padding: 16px;
            }
            
            .mobile-modal__footer {
                padding: 16px;
                flex-direction: column;
            }
            
            @keyframes modalSlideIn {
                from {
                    opacity: 0;
                    transform: translateY(100%);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }
        }
        </style>
        
        <script>
        function openModal(modalId) {
            const modal = document.getElementById(modalId);
            if (modal) {
                modal.classList.add('active');
                document.body.style.overflow = 'hidden';
            }
        }
        
        function closeModal(modalId) {
            const modal = document.getElementById(modalId);
            if (modal) {
                modal.classList.remove('active');
                document.body.style.overflow = '';
            }
        }
        
        // Close modal on escape key
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                const activeModal = document.querySelector('.mobile-modal.active');
                if (activeModal) {
                    closeModal(activeModal.id);
                }
            }
        });
        </script>
        """
        
        return render_template_string(template,
                                    title=title,
                                    content=content,
                                    modal_id=modal_id,
                                    size=size,
                                    closable=closable,
                                    actions=actions,
                                    class_name=props.class_name or '',
                                    data_attributes=props.data_attributes or {})
