# app/core/social.py
"""
Social and collaboration features for domain reseller application.
Implements user communities, domain sharing, and collaborative investing.
"""

import logging
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, asdict
from enum import Enum
import json
import uuid

class CommunityType(Enum):
    """Community types."""
    PUBLIC = "public"
    PRIVATE = "private"
    INVITE_ONLY = "invite_only"

class MemberRole(Enum):
    """Member roles in communities."""
    OWNER = "owner"
    ADMIN = "admin"
    MODERATOR = "moderator"
    MEMBER = "member"
    GUEST = "guest"

class PostType(Enum):
    """Post types in communities."""
    DISCUSSION = "discussion"
    DOMAIN_SHARE = "domain_share"
    MARKET_ANALYSIS = "market_analysis"
    INVESTMENT_OPPORTUNITY = "investment_opportunity"
    SUCCESS_STORY = "success_story"
    QUESTION = "question"

class InvestmentType(Enum):
    """Collaborative investment types."""
    SYNDICATE = "syndicate"
    POOL = "pool"
    PARTNERSHIP = "partnership"
    CROWDFUND = "crowdfund"

@dataclass
class User:
    """User profile data structure."""
    user_id: str
    username: str
    email: str
    display_name: str
    bio: Optional[str]
    avatar_url: Optional[str]
    reputation_score: int
    verified: bool
    created_at: datetime
    last_active: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'user_id': self.user_id,
            'username': self.username,
            'display_name': self.display_name,
            'bio': self.bio,
            'avatar_url': self.avatar_url,
            'reputation_score': self.reputation_score,
            'verified': self.verified,
            'created_at': self.created_at.isoformat(),
            'last_active': self.last_active.isoformat()
        }

@dataclass
class Community:
    """Community data structure."""
    community_id: str
    name: str
    description: str
    type: CommunityType
    owner_id: str
    member_count: int
    created_at: datetime
    tags: List[str]
    rules: List[str]
    is_active: bool
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'community_id': self.community_id,
            'name': self.name,
            'description': self.description,
            'type': self.type.value,
            'owner_id': self.owner_id,
            'member_count': self.member_count,
            'created_at': self.created_at.isoformat(),
            'tags': self.tags,
            'rules': self.rules,
            'is_active': self.is_active
        }

@dataclass
class Post:
    """Community post data structure."""
    post_id: str
    community_id: str
    author_id: str
    title: str
    content: str
    post_type: PostType
    tags: List[str]
    likes: int
    comments: int
    created_at: datetime
    updated_at: Optional[datetime]
    is_pinned: bool
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'post_id': self.post_id,
            'community_id': self.community_id,
            'author_id': self.author_id,
            'title': self.title,
            'content': self.content,
            'post_type': self.post_type.value,
            'tags': self.tags,
            'likes': self.likes,
            'comments': self.comments,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_pinned': self.is_pinned,
            'metadata': self.metadata
        }

@dataclass
class CollaborativeInvestment:
    """Collaborative investment data structure."""
    investment_id: str
    name: str
    description: str
    investment_type: InvestmentType
    target_amount: float
    raised_amount: float
    domain: str
    organizer_id: str
    participants: List[str]
    min_contribution: float
    max_contribution: Optional[float]
    deadline: datetime
    status: str
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'investment_id': self.investment_id,
            'name': self.name,
            'description': self.description,
            'investment_type': self.investment_type.value,
            'target_amount': self.target_amount,
            'raised_amount': self.raised_amount,
            'domain': self.domain,
            'organizer_id': self.organizer_id,
            'participants': self.participants,
            'min_contribution': self.min_contribution,
            'max_contribution': self.max_contribution,
            'deadline': self.deadline.isoformat(),
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

class CommunityManager:
    """Community management system."""
    
    def __init__(self):
        self.communities = {}
        self.memberships = {}  # user_id -> [community_ids]
        self.posts = {}
        self.logger = logging.getLogger('social.community')
    
    def create_community(self, name: str, description: str, owner_id: str,
                        community_type: CommunityType = CommunityType.PUBLIC,
                        tags: List[str] = None) -> Dict[str, Any]:
        """Create a new community."""
        community_id = str(uuid.uuid4())
        
        community = Community(
            community_id=community_id,
            name=name,
            description=description,
            type=community_type,
            owner_id=owner_id,
            member_count=1,
            created_at=datetime.utcnow(),
            tags=tags or [],
            rules=[
                "Be respectful to all members",
                "No spam or self-promotion without permission",
                "Share valuable insights and experiences",
                "Follow platform guidelines"
            ],
            is_active=True
        )
        
        self.communities[community_id] = community
        
        # Add owner as member
        if owner_id not in self.memberships:
            self.memberships[owner_id] = []
        self.memberships[owner_id].append(community_id)
        
        self.logger.info(f"Created community: {name} by {owner_id}")
        
        return {
            'success': True,
            'community': community.to_dict(),
            'message': f'Community "{name}" created successfully'
        }
    
    def join_community(self, user_id: str, community_id: str) -> Dict[str, Any]:
        """Join a community."""
        if community_id not in self.communities:
            return {'success': False, 'error': 'Community not found'}
        
        community = self.communities[community_id]
        
        if community.type == CommunityType.PRIVATE:
            return {'success': False, 'error': 'Community is private - invitation required'}
        
        # Check if already a member
        if user_id in self.memberships and community_id in self.memberships[user_id]:
            return {'success': False, 'error': 'Already a member of this community'}
        
        # Add membership
        if user_id not in self.memberships:
            self.memberships[user_id] = []
        self.memberships[user_id].append(community_id)
        
        # Update member count
        community.member_count += 1
        
        self.logger.info(f"User {user_id} joined community {community.name}")
        
        return {
            'success': True,
            'message': f'Successfully joined "{community.name}"'
        }
    
    def create_post(self, community_id: str, author_id: str, title: str, content: str,
                   post_type: PostType = PostType.DISCUSSION, tags: List[str] = None,
                   metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create a new post in a community."""
        if community_id not in self.communities:
            return {'success': False, 'error': 'Community not found'}
        
        # Check if user is a member
        if author_id not in self.memberships or community_id not in self.memberships[author_id]:
            return {'success': False, 'error': 'Must be a community member to post'}
        
        post_id = str(uuid.uuid4())
        
        post = Post(
            post_id=post_id,
            community_id=community_id,
            author_id=author_id,
            title=title,
            content=content,
            post_type=post_type,
            tags=tags or [],
            likes=0,
            comments=0,
            created_at=datetime.utcnow(),
            updated_at=None,
            is_pinned=False,
            metadata=metadata or {}
        )
        
        self.posts[post_id] = post
        
        self.logger.info(f"Created post: {title} in {community_id}")
        
        return {
            'success': True,
            'post': post.to_dict(),
            'message': 'Post created successfully'
        }
    
    def get_community_posts(self, community_id: str, limit: int = 20,
                           post_type: PostType = None) -> List[Dict[str, Any]]:
        """Get posts from a community."""
        community_posts = [
            post for post in self.posts.values()
            if post.community_id == community_id
        ]
        
        if post_type:
            community_posts = [p for p in community_posts if p.post_type == post_type]
        
        # Sort by creation date (newest first)
        community_posts.sort(key=lambda x: x.created_at, reverse=True)
        
        return [post.to_dict() for post in community_posts[:limit]]
    
    def like_post(self, post_id: str, user_id: str) -> Dict[str, Any]:
        """Like a post."""
        if post_id not in self.posts:
            return {'success': False, 'error': 'Post not found'}
        
        post = self.posts[post_id]
        post.likes += 1
        
        return {
            'success': True,
            'likes': post.likes,
            'message': 'Post liked'
        }
    
    def get_user_communities(self, user_id: str) -> List[Dict[str, Any]]:
        """Get communities a user is a member of."""
        if user_id not in self.memberships:
            return []
        
        user_communities = []
        for community_id in self.memberships[user_id]:
            if community_id in self.communities:
                user_communities.append(self.communities[community_id].to_dict())
        
        return user_communities
    
    def search_communities(self, query: str, tags: List[str] = None) -> List[Dict[str, Any]]:
        """Search for communities."""
        results = []
        
        for community in self.communities.values():
            if not community.is_active:
                continue
            
            # Text search
            if query.lower() in community.name.lower() or query.lower() in community.description.lower():
                results.append(community)
                continue
            
            # Tag search
            if tags and any(tag in community.tags for tag in tags):
                results.append(community)
        
        return [community.to_dict() for community in results]

class CollaborativeInvestmentManager:
    """Collaborative investment management system."""
    
    def __init__(self):
        self.investments = {}
        self.participations = {}  # user_id -> [investment_ids]
        self.contributions = {}  # investment_id -> {user_id: amount}
        self.logger = logging.getLogger('social.investment')
    
    def create_investment_opportunity(self, name: str, description: str, domain: str,
                                   target_amount: float, organizer_id: str,
                                   investment_type: InvestmentType = InvestmentType.SYNDICATE,
                                   min_contribution: float = 100,
                                   max_contribution: float = None,
                                   deadline_days: int = 30) -> Dict[str, Any]:
        """Create a collaborative investment opportunity."""
        investment_id = str(uuid.uuid4())
        
        investment = CollaborativeInvestment(
            investment_id=investment_id,
            name=name,
            description=description,
            investment_type=investment_type,
            target_amount=target_amount,
            raised_amount=0.0,
            domain=domain,
            organizer_id=organizer_id,
            participants=[],
            min_contribution=min_contribution,
            max_contribution=max_contribution,
            deadline=datetime.utcnow() + timedelta(days=deadline_days),
            status='open',
            created_at=datetime.utcnow()
        )
        
        self.investments[investment_id] = investment
        self.contributions[investment_id] = {}
        
        self.logger.info(f"Created investment opportunity: {name} for {domain}")
        
        return {
            'success': True,
            'investment': investment.to_dict(),
            'message': f'Investment opportunity "{name}" created'
        }
    
    def contribute_to_investment(self, investment_id: str, user_id: str,
                               amount: float) -> Dict[str, Any]:
        """Contribute to a collaborative investment."""
        if investment_id not in self.investments:
            return {'success': False, 'error': 'Investment not found'}
        
        investment = self.investments[investment_id]
        
        if investment.status != 'open':
            return {'success': False, 'error': 'Investment is not open for contributions'}
        
        if datetime.utcnow() > investment.deadline:
            return {'success': False, 'error': 'Investment deadline has passed'}
        
        if amount < investment.min_contribution:
            return {'success': False, 'error': f'Minimum contribution is ${investment.min_contribution}'}
        
        if investment.max_contribution and amount > investment.max_contribution:
            return {'success': False, 'error': f'Maximum contribution is ${investment.max_contribution}'}
        
        # Check if this would exceed target
        if investment.raised_amount + amount > investment.target_amount:
            return {'success': False, 'error': 'Contribution would exceed target amount'}
        
        # Add contribution
        if user_id not in self.contributions[investment_id]:
            self.contributions[investment_id][user_id] = 0
            investment.participants.append(user_id)
        
        self.contributions[investment_id][user_id] += amount
        investment.raised_amount += amount
        
        # Add to user participations
        if user_id not in self.participations:
            self.participations[user_id] = []
        if investment_id not in self.participations[user_id]:
            self.participations[user_id].append(investment_id)
        
        # Check if target reached
        if investment.raised_amount >= investment.target_amount:
            investment.status = 'funded'
        
        self.logger.info(f"User {user_id} contributed ${amount} to {investment.name}")
        
        return {
            'success': True,
            'contribution_amount': amount,
            'total_raised': investment.raised_amount,
            'target_amount': investment.target_amount,
            'percentage_funded': (investment.raised_amount / investment.target_amount * 100),
            'message': f'Contributed ${amount} successfully'
        }
    
    def get_investment_details(self, investment_id: str) -> Dict[str, Any]:
        """Get detailed information about an investment."""
        if investment_id not in self.investments:
            return {'success': False, 'error': 'Investment not found'}
        
        investment = self.investments[investment_id]
        contributions = self.contributions.get(investment_id, {})
        
        return {
            'success': True,
            'investment': investment.to_dict(),
            'contributions': contributions,
            'percentage_funded': (investment.raised_amount / investment.target_amount * 100),
            'days_remaining': max(0, (investment.deadline - datetime.utcnow()).days)
        }
    
    def get_user_investments(self, user_id: str) -> List[Dict[str, Any]]:
        """Get investments a user is participating in."""
        if user_id not in self.participations:
            return []
        
        user_investments = []
        for investment_id in self.participations[user_id]:
            if investment_id in self.investments:
                investment = self.investments[investment_id]
                contribution = self.contributions[investment_id].get(user_id, 0)
                
                investment_data = investment.to_dict()
                investment_data['user_contribution'] = contribution
                investment_data['user_percentage'] = (contribution / investment.raised_amount * 100) if investment.raised_amount > 0 else 0
                
                user_investments.append(investment_data)
        
        return user_investments
    
    def search_investments(self, query: str = None, investment_type: InvestmentType = None,
                         status: str = None) -> List[Dict[str, Any]]:
        """Search for investment opportunities."""
        results = []
        
        for investment in self.investments.values():
            # Text search
            if query and query.lower() not in investment.name.lower() and query.lower() not in investment.description.lower():
                continue
            
            # Type filter
            if investment_type and investment.investment_type != investment_type:
                continue
            
            # Status filter
            if status and investment.status != status:
                continue
            
            results.append(investment.to_dict())
        
        # Sort by creation date (newest first)
        results.sort(key=lambda x: x['created_at'], reverse=True)
        
        return results

class SocialManager:
    """Main social features manager."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.community_manager = CommunityManager()
        self.investment_manager = CollaborativeInvestmentManager()
        self.users = {}
        self.logger = logging.getLogger('social.manager')
    
    def create_user_profile(self, user_id: str, username: str, email: str,
                          display_name: str, bio: str = None) -> Dict[str, Any]:
        """Create user profile."""
        user = User(
            user_id=user_id,
            username=username,
            email=email,
            display_name=display_name,
            bio=bio,
            avatar_url=None,
            reputation_score=100,  # Starting reputation
            verified=False,
            created_at=datetime.utcnow(),
            last_active=datetime.utcnow()
        )
        
        self.users[user_id] = user
        
        return {
            'success': True,
            'user': user.to_dict(),
            'message': 'User profile created'
        }
    
    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """Get user profile."""
        if user_id not in self.users:
            return {'success': False, 'error': 'User not found'}
        
        user = self.users[user_id]
        
        # Get additional stats
        communities = self.community_manager.get_user_communities(user_id)
        investments = self.investment_manager.get_user_investments(user_id)
        
        profile_data = user.to_dict()
        profile_data['communities_count'] = len(communities)
        profile_data['investments_count'] = len(investments)
        
        return {
            'success': True,
            'profile': profile_data,
            'communities': communities,
            'investments': investments
        }
    
    def get_social_feed(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get personalized social feed for user."""
        feed_items = []
        
        # Get posts from user's communities
        user_communities = self.community_manager.get_user_communities(user_id)
        
        for community in user_communities:
            community_posts = self.community_manager.get_community_posts(
                community['community_id'], limit=5
            )
            
            for post in community_posts:
                post['source'] = 'community'
                post['community_name'] = community['name']
                feed_items.append(post)
        
        # Get investment opportunities
        open_investments = self.investment_manager.search_investments(status='open')
        for investment in open_investments[:5]:
            investment['source'] = 'investment'
            feed_items.append(investment)
        
        # Sort by creation date
        feed_items.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        return feed_items[:limit]
    
    def get_social_stats(self) -> Dict[str, Any]:
        """Get social platform statistics."""
        return {
            'total_users': len(self.users),
            'total_communities': len(self.community_manager.communities),
            'total_posts': len(self.community_manager.posts),
            'total_investments': len(self.investment_manager.investments),
            'active_investments': len([
                inv for inv in self.investment_manager.investments.values()
                if inv.status == 'open'
            ])
        }

# Global social manager instance
social_manager = SocialManager()
