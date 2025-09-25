import os
import json
from typing import List, Dict, Optional, Tuple
import numpy as np
from moviepy.editor import (
    ImageClip, VideoFileClip, CompositeVideoClip, 
    concatenate_videoclips, concatenate_audioclips, TextClip, ColorClip, AudioFileClip
)
from moviepy.video.fx import resize, fadein, fadeout
from moviepy.video.tools.drawing import color_gradient
import logging

logger = logging.getLogger(__name__)

class TikTokVideoGenerator:
    """
    Generates TikTok-style videos from Instagram screenshots with transitions and effects.
    """
    
    def __init__(self, output_dir: str = "videos", 
                 resolution: Tuple[int, int] = (1080, 1920), 
                 fps: int = 30):
        """
        Initialize the TikTok video generator.
        
        Args:
            output_dir: Directory to save generated videos
            resolution: Video resolution (width, height)
            fps: Frames per second
        """
        self.output_dir = output_dir
        self.resolution = resolution
        self.fps = fps
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Default video settings
        self.default_duration = 3.0  # seconds per image
        self.transition_duration = 0.5  # seconds for transitions
        
    def create_image_clip(self, image_path: str, duration: float, 
                         effect: str = "zoom") -> ImageClip:
        """
        Create a video clip from an image with effects.
        
        Args:
            image_path: Path to the image file
            duration: Duration of the clip in seconds
            effect: Effect to apply ("zoom", "pan", "fade", "static")
            
        Returns:
            ImageClip with applied effects
        """
        try:
            # Create base image clip
            clip = ImageClip(image_path, duration=duration)
            clip = clip.resize(self.resolution)
            
            # Apply effects based on type
            if effect == "zoom":
                clip = self._apply_zoom_effect(clip)
            elif effect == "pan":
                clip = self._apply_pan_effect(clip)
            elif effect == "fade":
                clip = self._apply_fade_effect(clip)
            elif effect == "pulse":
                clip = self._apply_pulse_effect(clip)
            # "static" means no effect
            
            logger.info(f"Created {effect} clip from {image_path}")
            return clip
            
        except Exception as e:
            logger.error(f"Error creating clip from {image_path}: {e}")
            # Return a black clip as fallback
            return ColorClip(size=self.resolution, color=(0, 0, 0), duration=duration)
    
    def _apply_zoom_effect(self, clip: ImageClip) -> ImageClip:
        """Apply a smooth zoom effect to the clip."""
        def zoom_function(t):
            # Zoom from 100% to 110% over the duration
            zoom_factor = 1.0 + 0.1 * (t / clip.duration)
            return zoom_factor
        
        return clip.resize(lambda t: zoom_function(t))
    
    def _apply_pan_effect(self, clip: ImageClip) -> ImageClip:
        """Apply a panning effect to the clip."""
        def pan_function(t):
            # Pan horizontally
            progress = t / clip.duration
            x_offset = int(50 * np.sin(progress * np.pi))  # Smooth pan
            return ('center', ('center', x_offset))
        
        return clip.set_position(pan_function)
    
    def _apply_fade_effect(self, clip: ImageClip) -> ImageClip:
        """Apply fade in and fade out effects."""
        fade_duration = min(0.5, clip.duration / 4)
        return clip.fadein(fade_duration).fadeout(fade_duration)
    
    def _apply_pulse_effect(self, clip: ImageClip) -> ImageClip:
        """Apply a subtle pulsing effect."""
        def pulse_function(t):
            # Pulse between 95% and 105% size
            pulse_factor = 1.0 + 0.05 * np.sin(2 * np.pi * t)
            return pulse_factor
        
        return clip.resize(lambda t: pulse_function(t))
    
    def create_transition(self, clip1: ImageClip, clip2: ImageClip, 
                         transition_type: str = "crossfade") -> VideoFileClip:
        """
        Create a transition between two clips.
        
        Args:
            clip1: First clip
            clip2: Second clip
            transition_type: Type of transition ("crossfade", "slide", "zoom", "wipe")
            
        Returns:
            Composite clip with transition
        """
        try:
            if transition_type == "crossfade":
                return self._crossfade_transition(clip1, clip2)
            elif transition_type == "slide":
                return self._slide_transition(clip1, clip2)
            elif transition_type == "zoom":
                return self._zoom_transition(clip1, clip2)
            elif transition_type == "wipe":
                return self._wipe_transition(clip1, clip2)
            else:
                # Default to crossfade
                return self._crossfade_transition(clip1, clip2)
                
        except Exception as e:
            logger.error(f"Error creating transition: {e}")
            # Return clips without transition as fallback
            return concatenate_videoclips([clip1, clip2])
    
    def _crossfade_transition(self, clip1: ImageClip, clip2: ImageClip) -> VideoFileClip:
        """Create a crossfade transition between clips."""
        # Adjust clip durations for overlap
        clip1_main = clip1.subclip(0, clip1.duration - self.transition_duration)
        clip1_fade = clip1.subclip(clip1.duration - self.transition_duration).fadeout(self.transition_duration)
        clip2_fade = clip2.subclip(0, self.transition_duration).fadein(self.transition_duration)
        clip2_main = clip2.subclip(self.transition_duration)
        
        # Create composite for the transition
        transition_part = CompositeVideoClip([clip1_fade, clip2_fade])
        
        # Concatenate all parts
        return concatenate_videoclips([clip1_main, transition_part, clip2_main])
    
    def _slide_transition(self, clip1: ImageClip, clip2: ImageClip) -> VideoFileClip:
        """Create a slide transition between clips."""
        # Slide clip2 from right to center
        def slide_position(t):
            progress = t / self.transition_duration
            x_pos = self.resolution[0] * (1 - progress)  # From right to center
            return (x_pos, 'center')
        
        clip1_part = clip1.subclip(0, clip1.duration - self.transition_duration)
        transition_clip1 = clip1.subclip(clip1.duration - self.transition_duration)
        
        transition_clip2 = clip2.subclip(0, self.transition_duration)
        transition_clip2 = transition_clip2.set_position(slide_position)
        
        clip2_part = clip2.subclip(self.transition_duration)
        
        # Composite transition
        transition_part = CompositeVideoClip([transition_clip1, transition_clip2])
        
        return concatenate_videoclips([clip1_part, transition_part, clip2_part])
    
    def _zoom_transition(self, clip1: ImageClip, clip2: ImageClip) -> VideoFileClip:
        """Create a zoom transition between clips."""
        # Zoom out clip1 and zoom in clip2
        clip1_part = clip1.subclip(0, clip1.duration - self.transition_duration)
        
        def zoom_out(t):
            progress = t / self.transition_duration
            return 1.0 - 0.3 * progress  # Zoom out to 70%
        
        def zoom_in(t):
            progress = t / self.transition_duration
            return 0.7 + 0.3 * progress  # Zoom in from 70% to 100%
        
        transition_clip1 = clip1.subclip(clip1.duration - self.transition_duration)
        transition_clip1 = transition_clip1.resize(lambda t: zoom_out(t)).fadeout(self.transition_duration)
        
        transition_clip2 = clip2.subclip(0, self.transition_duration)
        transition_clip2 = transition_clip2.resize(lambda t: zoom_in(t)).fadein(self.transition_duration)
        
        clip2_part = clip2.subclip(self.transition_duration)
        
        # Composite transition
        transition_part = CompositeVideoClip([transition_clip1, transition_clip2])
        
        return concatenate_videoclips([clip1_part, transition_part, clip2_part])
    
    def _wipe_transition(self, clip1: ImageClip, clip2: ImageClip) -> VideoFileClip:
        """Create a wipe transition between clips."""
        # Simple wipe from bottom to top
        def wipe_mask(t):
            progress = t / self.transition_duration
            mask_height = int(self.resolution[1] * progress)
            
            # Create mask array
            mask = np.zeros(self.resolution[::-1])  # Height x Width
            mask[-mask_height:, :] = 1  # Wipe from bottom
            
            return mask
        
        clip1_part = clip1.subclip(0, clip1.duration - self.transition_duration)
        
        transition_clip1 = clip1.subclip(clip1.duration - self.transition_duration)
        transition_clip2 = clip2.subclip(0, self.transition_duration)
        
        # Apply mask to clip2
        transition_clip2 = transition_clip2.set_mask(lambda t: wipe_mask(t))
        
        clip2_part = clip2.subclip(self.transition_duration)
        
        # Composite transition
        transition_part = CompositeVideoClip([transition_clip1, transition_clip2])
        
        return concatenate_videoclips([clip1_part, transition_part, clip2_part])
    
    def add_text_overlay(self, clip: VideoFileClip, text: str, 
                        position: str = "bottom", duration: Optional[float] = None) -> VideoFileClip:
        """
        Add text overlay to video clip.
        
        Args:
            clip: Video clip to add text to
            text: Text to overlay
            position: Position of text ("top", "bottom", "center")
            duration: Duration of text (None = full clip duration)
            
        Returns:
            Composite video clip with text overlay
        """
        try:
            if duration is None:
                duration = clip.duration
            
            # Define text position
            if position == "top":
                text_position = ('center', 100)
            elif position == "bottom":
                text_position = ('center', self.resolution[1] - 150)
            else:  # center
                text_position = 'center'
            
            # Create text clip
            text_clip = TextClip(
                text,
                fontsize=50,
                color='white',
                font='Arial-Bold',
                stroke_color='black',
                stroke_width=2
            ).set_duration(duration).set_position(text_position)
            
            # Add fade effects to text
            text_clip = text_clip.fadein(0.5).fadeout(0.5)
            
            # Composite with main clip
            return CompositeVideoClip([clip, text_clip])
            
        except Exception as e:
            logger.error(f"Error adding text overlay: {e}")
            return clip
    
    def generate_video(self, image_paths: List[str], output_filename: str,
                      effects: Optional[List[str]] = None,
                      transitions: Optional[List[str]] = None,
                      durations: Optional[List[float]] = None,
                      texts: Optional[List[str]] = None,
                      background_music: Optional[str] = None) -> str:
        """
        Generate a TikTok-style video from image paths.
        
        Args:
            image_paths: List of image file paths
            output_filename: Name of output video file
            effects: List of effects for each image
            transitions: List of transition types between images
            durations: List of durations for each image
            texts: List of text overlays for each image
            background_music: Path to background music file
            
        Returns:
            Path to generated video file
        """
        if not image_paths:
            logger.error("No image paths provided")
            return ""
        
        try:
            # Set default values
            num_images = len(image_paths)
            effects = effects or ['zoom'] * num_images
            transitions = transitions or ['crossfade'] * (num_images - 1)
            durations = durations or [self.default_duration] * num_images
            texts = texts or [None] * num_images
            
            logger.info(f"Generating video with {num_images} images")
            
            # Create clips from images
            clips = []
            for i, (image_path, effect, duration, text) in enumerate(zip(image_paths, effects, durations, texts)):
                logger.info(f"Processing image {i+1}/{num_images}: {os.path.basename(image_path)}")
                
                # Create image clip with effect
                clip = self.create_image_clip(image_path, duration, effect)
                
                # Add text overlay if provided
                if text:
                    clip = self.add_text_overlay(clip, text)
                
                clips.append(clip)
            
            # Create transitions between clips
            if len(clips) > 1:
                final_clips = [clips[0]]
                
                for i in range(1, len(clips)):
                    transition_type = transitions[min(i-1, len(transitions)-1)]
                    logger.info(f"Creating {transition_type} transition {i}/{len(clips)-1}")
                    
                    # Note: For simplicity, we'll concatenate with crossfade
                    # More complex transitions would require more sophisticated implementation
                    prev_clip = clips[i-1]
                    curr_clip = clips[i]
                    
                    # Apply crossfade
                    curr_clip = curr_clip.crossfadein(self.transition_duration)
                    final_clips.append(curr_clip)
                
                final_video = concatenate_videoclips(final_clips, method="compose")
            else:
                final_video = clips[0]
            
            # Add background music if provided
            if background_music and os.path.exists(background_music):
                try:
                    audio = AudioFileClip(background_music)
                    
                    # Loop or trim audio to match video duration
                    if audio.duration < final_video.duration:
                        # Loop audio
                        loops_needed = int(final_video.duration / audio.duration) + 1
                        audio = concatenate_audioclips([audio] * loops_needed)
                    
                    # Trim to video duration and reduce volume
                    audio = audio.subclip(0, final_video.duration).volumex(0.3)
                    final_video = final_video.set_audio(audio)
                    
                    logger.info("Added background music")
                except Exception as e:
                    logger.warning(f"Could not add background music: {e}")
            
            # Generate output path
            output_path = os.path.join(self.output_dir, output_filename)
            if not output_filename.endswith(('.mp4', '.mov')):
                output_path += '.mp4'
            
            # Write video file
            logger.info(f"Writing video to {output_path}")
            final_video.write_videofile(
                output_path,
                fps=self.fps,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True,
                verbose=False,
                logger=None  # Suppress moviepy logs
            )
            
            # Clean up clips
            final_video.close()
            for clip in clips:
                clip.close()
            
            logger.info(f"Video generated successfully: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating video: {e}")
            return ""
    
    def create_slideshow_video(self, image_paths: List[str], output_filename: str,
                              slide_duration: float = 2.0,
                              transition_type: str = "crossfade") -> str:
        """
        Create a simple slideshow video with consistent timing.
        
        Args:
            image_paths: List of image file paths
            output_filename: Output video filename
            slide_duration: Duration for each slide
            transition_type: Type of transition between slides
            
        Returns:
            Path to generated video
        """
        effects = ['fade'] * len(image_paths)
        transitions = [transition_type] * (len(image_paths) - 1)
        durations = [slide_duration] * len(image_paths)
        
        return self.generate_video(
            image_paths=image_paths,
            output_filename=output_filename,
            effects=effects,
            transitions=transitions,
            durations=durations
        )


if __name__ == "__main__":
    # Example usage
    generator = TikTokVideoGenerator()
    
    # Test with sample images (you'll need actual image files)
    test_images = ["test1.jpg", "test2.jpg", "test3.jpg"]
    
    # Generate video
    video_path = generator.create_slideshow_video(
        image_paths=test_images,
        output_filename="test_tiktok_video.mp4",
        slide_duration=3.0
    )
    
    print(f"Generated video: {video_path}")