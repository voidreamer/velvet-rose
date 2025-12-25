-- Velvet Rose - Supabase Database Schema
-- Run this in Supabase SQL Editor

-- ============================================
-- PROFILES (extends auth.users)
-- ============================================
CREATE TABLE IF NOT EXISTS profiles (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  username TEXT UNIQUE,
  display_name TEXT,
  avatar_url TEXT,
  bio TEXT,
  is_creator BOOLEAN DEFAULT false,
  subscription_tier TEXT DEFAULT 'free', -- free, creator, premium
  total_xp INTEGER DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

-- Policies
CREATE POLICY "Public profiles are viewable by everyone" 
  ON profiles FOR SELECT 
  USING (true);

CREATE POLICY "Users can update own profile" 
  ON profiles FOR UPDATE 
  USING (auth.uid() = id);

CREATE POLICY "Users can insert own profile" 
  ON profiles FOR INSERT 
  WITH CHECK (auth.uid() = id);

-- ============================================
-- STORIES
-- ============================================
CREATE TABLE IF NOT EXISTS stories (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  creator_id UUID REFERENCES profiles(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  description TEXT,
  cover_image_url TEXT,
  genre TEXT[] DEFAULT ARRAY[]::TEXT[],
  story_type TEXT NOT NULL DEFAULT 'branching', -- 'branching' | 'linear'
  theme_config JSONB DEFAULT '{}'::JSONB,
  is_published BOOLEAN DEFAULT false,
  is_premium BOOLEAN DEFAULT false,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE stories ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Published stories are viewable by everyone" 
  ON stories FOR SELECT 
  USING (is_published = true OR creator_id = auth.uid());

CREATE POLICY "Creators can insert stories" 
  ON stories FOR INSERT 
  WITH CHECK (creator_id = auth.uid());

CREATE POLICY "Creators can update own stories" 
  ON stories FOR UPDATE 
  USING (creator_id = auth.uid());

CREATE POLICY "Creators can delete own stories" 
  ON stories FOR DELETE 
  USING (creator_id = auth.uid());

-- ============================================
-- STORY NODES
-- ============================================
CREATE TABLE IF NOT EXISTS story_nodes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  story_id UUID REFERENCES stories(id) ON DELETE CASCADE,
  node_type TEXT NOT NULL DEFAULT 'narrative', -- 'narrative' | 'choice' | 'ending'
  title TEXT,
  content TEXT NOT NULL,
  background_image_url TEXT,
  ambient_audio_url TEXT,
  narration_audio_url TEXT,
  character_portraits JSONB DEFAULT '[]'::JSONB, -- [{characterId, emotion, position}]
  order_index INTEGER DEFAULT 0,
  metadata JSONB DEFAULT '{}'::JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE story_nodes ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Nodes are viewable for published stories" 
  ON story_nodes FOR SELECT 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = story_nodes.story_id 
      AND (stories.is_published = true OR stories.creator_id = auth.uid())
    )
  );

CREATE POLICY "Creators can manage nodes" 
  ON story_nodes FOR ALL 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = story_nodes.story_id 
      AND stories.creator_id = auth.uid()
    )
  );

-- ============================================
-- STORY CHOICES
-- ============================================
CREATE TABLE IF NOT EXISTS story_choices (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  from_node_id UUID REFERENCES story_nodes(id) ON DELETE CASCADE,
  to_node_id UUID REFERENCES story_nodes(id) ON DELETE CASCADE,
  choice_text TEXT NOT NULL,
  required_item_id UUID,
  grants_item_id UUID,
  condition JSONB DEFAULT '{}'::JSONB,
  order_index INTEGER DEFAULT 0
);

ALTER TABLE story_choices ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Choices are viewable with nodes" 
  ON story_choices FOR SELECT 
  USING (
    EXISTS (
      SELECT 1 FROM story_nodes 
      JOIN stories ON stories.id = story_nodes.story_id
      WHERE story_nodes.id = story_choices.from_node_id 
      AND (stories.is_published = true OR stories.creator_id = auth.uid())
    )
  );

CREATE POLICY "Creators can manage choices" 
  ON story_choices FOR ALL 
  USING (
    EXISTS (
      SELECT 1 FROM story_nodes 
      JOIN stories ON stories.id = story_nodes.story_id
      WHERE story_nodes.id = story_choices.from_node_id 
      AND stories.creator_id = auth.uid()
    )
  );

-- ============================================
-- CHARACTERS
-- ============================================
CREATE TABLE IF NOT EXISTS characters (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  story_id UUID REFERENCES stories(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  description TEXT,
  portrait_emotions JSONB DEFAULT '{}'::JSONB -- {neutral: url, happy: url, ...}
);

ALTER TABLE characters ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Characters viewable with stories" 
  ON characters FOR SELECT 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = characters.story_id 
      AND (stories.is_published = true OR stories.creator_id = auth.uid())
    )
  );

CREATE POLICY "Creators can manage characters" 
  ON characters FOR ALL 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = characters.story_id 
      AND stories.creator_id = auth.uid()
    )
  );

-- ============================================
-- INVENTORY ITEMS
-- ============================================
CREATE TABLE IF NOT EXISTS inventory_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  story_id UUID REFERENCES stories(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  description TEXT,
  icon_url TEXT,
  item_type TEXT DEFAULT 'collectible', -- 'key_item' | 'collectible' | 'gift'
  is_functional BOOLEAN DEFAULT false
);

ALTER TABLE inventory_items ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Items viewable with stories" 
  ON inventory_items FOR SELECT 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = inventory_items.story_id 
      AND (stories.is_published = true OR stories.creator_id = auth.uid())
    )
  );

CREATE POLICY "Creators can manage items" 
  ON inventory_items FOR ALL 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = inventory_items.story_id 
      AND stories.creator_id = auth.uid()
    )
  );

-- ============================================
-- LORE ENTRIES
-- ============================================
CREATE TABLE IF NOT EXISTS lore_entries (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  story_id UUID REFERENCES stories(id) ON DELETE CASCADE,
  category TEXT DEFAULT 'item', -- 'character' | 'location' | 'item' | 'event'
  title TEXT NOT NULL,
  content TEXT,
  image_url TEXT,
  unlock_condition JSONB DEFAULT '{}'::JSONB -- {node_id: uuid} etc
);

ALTER TABLE lore_entries ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Lore viewable with stories" 
  ON lore_entries FOR SELECT 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = lore_entries.story_id 
      AND (stories.is_published = true OR stories.creator_id = auth.uid())
    )
  );

CREATE POLICY "Creators can manage lore" 
  ON lore_entries FOR ALL 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = lore_entries.story_id 
      AND stories.creator_id = auth.uid()
    )
  );

-- ============================================
-- USER PROGRESS
-- ============================================
CREATE TABLE IF NOT EXISTS user_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES profiles(id) ON DELETE CASCADE,
  story_id UUID REFERENCES stories(id) ON DELETE CASCADE,
  current_node_id UUID REFERENCES story_nodes(id),
  inventory JSONB DEFAULT '[]'::JSONB,
  unlocked_lore JSONB DEFAULT '[]'::JSONB,
  choices_made JSONB DEFAULT '[]'::JSONB,
  started_at TIMESTAMPTZ DEFAULT NOW(),
  last_played_at TIMESTAMPTZ DEFAULT NOW(),
  completed BOOLEAN DEFAULT false,
  UNIQUE(user_id, story_id)
);

ALTER TABLE user_progress ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own progress" 
  ON user_progress FOR SELECT 
  USING (user_id = auth.uid());

CREATE POLICY "Users can insert own progress" 
  ON user_progress FOR INSERT 
  WITH CHECK (user_id = auth.uid());

CREATE POLICY "Users can update own progress" 
  ON user_progress FOR UPDATE 
  USING (user_id = auth.uid());

-- ============================================
-- ACHIEVEMENTS
-- ============================================
CREATE TABLE IF NOT EXISTS achievements (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  description TEXT,
  icon_url TEXT,
  xp_reward INTEGER DEFAULT 10,
  rarity TEXT DEFAULT 'common' -- common, rare, epic, legendary
);

ALTER TABLE achievements ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Achievements are viewable by everyone" 
  ON achievements FOR SELECT 
  USING (true);

-- ============================================
-- USER ACHIEVEMENTS
-- ============================================
CREATE TABLE IF NOT EXISTS user_achievements (
  user_id UUID REFERENCES profiles(id) ON DELETE CASCADE,
  achievement_id UUID REFERENCES achievements(id) ON DELETE CASCADE,
  unlocked_at TIMESTAMPTZ DEFAULT NOW(),
  PRIMARY KEY (user_id, achievement_id)
);

ALTER TABLE user_achievements ENABLE ROW LEVEL SECURITY;

CREATE POLICY "User achievements are viewable by everyone" 
  ON user_achievements FOR SELECT 
  USING (true);

CREATE POLICY "Users can insert own achievements" 
  ON user_achievements FOR INSERT 
  WITH CHECK (user_id = auth.uid());

-- ============================================
-- LEAGUES
-- ============================================
CREATE TABLE IF NOT EXISTS leagues (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  min_xp INTEGER NOT NULL,
  max_xp INTEGER NOT NULL,
  icon_url TEXT
);

ALTER TABLE leagues ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Leagues are viewable by everyone" 
  ON leagues FOR SELECT 
  USING (true);

-- Insert default leagues
INSERT INTO leagues (name, min_xp, max_xp) VALUES
  ('Shadow', 0, 99),
  ('Twilight', 100, 499),
  ('Obsidian', 500, 1499),
  ('Crimson', 1500, 4999),
  ('Velvet', 5000, 999999)
ON CONFLICT DO NOTHING;

-- ============================================
-- STORY ASSETS
-- ============================================
CREATE TABLE IF NOT EXISTS story_assets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  story_id UUID REFERENCES stories(id) ON DELETE CASCADE,
  asset_type TEXT NOT NULL, -- 'image' | 'audio' | 'portrait'
  filename TEXT,
  s3_key TEXT,
  file_size INTEGER,
  uploaded_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE story_assets ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Assets viewable with stories" 
  ON story_assets FOR SELECT 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = story_assets.story_id 
      AND (stories.is_published = true OR stories.creator_id = auth.uid())
    )
  );

CREATE POLICY "Creators can manage assets" 
  ON story_assets FOR ALL 
  USING (
    EXISTS (
      SELECT 1 FROM stories 
      WHERE stories.id = story_assets.story_id 
      AND stories.creator_id = auth.uid()
    )
  );

-- ============================================
-- INDEXES
-- ============================================
CREATE INDEX IF NOT EXISTS idx_stories_creator ON stories(creator_id);
CREATE INDEX IF NOT EXISTS idx_stories_published ON stories(is_published);
CREATE INDEX IF NOT EXISTS idx_story_nodes_story ON story_nodes(story_id);
CREATE INDEX IF NOT EXISTS idx_story_choices_from ON story_choices(from_node_id);
CREATE INDEX IF NOT EXISTS idx_user_progress_user ON user_progress(user_id);
CREATE INDEX IF NOT EXISTS idx_user_progress_story ON user_progress(story_id);
CREATE INDEX IF NOT EXISTS idx_profiles_xp ON profiles(total_xp DESC);

-- ============================================
-- FUNCTIONS
-- ============================================

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_profiles_updated_at
  BEFORE UPDATE ON profiles
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER update_stories_updated_at
  BEFORE UPDATE ON stories
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at();

-- ============================================
-- SEED DEFAULT ACHIEVEMENTS
-- ============================================
INSERT INTO achievements (name, description, xp_reward, rarity) VALUES
  ('First Steps', 'Complete your first story', 50, 'common'),
  ('Collector', 'Collect 10 inventory items', 25, 'common'),
  ('Scholar', 'Unlock 10 lore entries', 25, 'common'),
  ('Decision Maker', 'Make 50 choices', 30, 'common'),
  ('Completionist', 'Complete 5 different stories', 100, 'rare'),
  ('Night Owl', 'Read a story at midnight', 20, 'rare'),
  ('True Ending', 'Discover a hidden ending', 75, 'epic'),
  ('Master Reader', 'Complete all stories', 200, 'legendary')
ON CONFLICT DO NOTHING;
