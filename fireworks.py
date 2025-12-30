#!/usr/bin/env python3
"""
Terminal Fireworks Show - A spectacular ASCII fireworks display!
Press 'q' to quit, SPACE to launch manual fireworks, 'r' for rapid fire mode
"""

import curses
import random
import math
import time
from dataclasses import dataclass
from typing import Optional

# Firework colors (curses color pair indices)
COLORS = list(range(1, 8))

# Spark characters for different effects
SPARK_CHARS = ['*', '.', '+', 'o', '●', '✦', '✧', '◆', '◇', '❋', '✴', '✵']
TRAIL_CHARS = ['|', ':', '.', ' ']
EXPLOSION_CHARS = ['@', '#', '*', '+', '.', ' ']

# Fun messages that appear during the show
MESSAGES = [
    "HAPPY NEW YEAR!",
    "CELEBRATE!",
    "WOW!",
    "AMAZING!",
    "SURPRISE!",
    "BOOM!",
    "SPECTACULAR!",
    "DAZZLING!",
]


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    char: str
    color: int
    life: float
    max_life: float
    gravity: float = 0.05
    drag: float = 0.98

    def update(self) -> bool:
        """Update particle position and return True if still alive."""
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.vx *= self.drag
        self.vy *= self.drag
        self.life -= 1
        return self.life > 0

    @property
    def brightness(self) -> float:
        """Return brightness based on remaining life."""
        return self.life / self.max_life


@dataclass
class Rocket:
    x: float
    y: float
    vy: float
    target_y: float
    color: int
    trail: list
    exploded: bool = False

    def update(self) -> bool:
        """Update rocket position, return True if still ascending."""
        if self.y > self.target_y:
            self.trail.append((self.x, self.y))
            if len(self.trail) > 8:
                self.trail.pop(0)
            self.y += self.vy
            self.vy *= 0.97
            return True
        return False


class FireworksShow:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.height, self.width = stdscr.getmaxyx()
        self.particles: list[Particle] = []
        self.rockets: list[Rocket] = []
        self.messages: list[tuple[str, int, int, int, float]] = []  # text, x, y, color, life
        self.rapid_fire = False
        self.frame_count = 0

        # Initialize colors
        curses.start_color()
        curses.use_default_colors()
        for i in range(1, 8):
            curses.init_pair(i, i, -1)

        # Dim colors for fading effects
        curses.init_pair(8, curses.COLOR_WHITE, -1)

        curses.curs_set(0)
        stdscr.nodelay(True)
        stdscr.timeout(30)

    def launch_rocket(self, x: Optional[float] = None):
        """Launch a new rocket from the bottom of the screen."""
        if x is None:
            x = random.randint(5, self.width - 5)

        target_y = random.randint(3, self.height // 3)
        rocket = Rocket(
            x=x,
            y=self.height - 2,
            vy=-1.5 - random.random(),
            target_y=target_y,
            color=random.choice(COLORS),
            trail=[]
        )
        self.rockets.append(rocket)

    def explode(self, x: float, y: float, color: int):
        """Create an explosion of particles at the given position."""
        explosion_type = random.choice(['circle', 'star', 'double', 'spiral', 'heart', 'ring'])
        num_particles = random.randint(30, 80)

        if explosion_type == 'circle':
            for _ in range(num_particles):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(0.3, 1.5)
                self.particles.append(Particle(
                    x=x, y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed * 0.5,
                    char=random.choice(SPARK_CHARS[:6]),
                    color=color,
                    life=random.randint(20, 50),
                    max_life=50,
                ))

        elif explosion_type == 'star':
            points = random.randint(5, 8)
            for i in range(num_particles):
                angle = (i / num_particles) * 2 * math.pi
                # Vary speed to create star points
                speed = 1.2 if i % (num_particles // points) < 2 else 0.6
                speed *= random.uniform(0.8, 1.2)
                self.particles.append(Particle(
                    x=x, y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed * 0.5,
                    char=random.choice(SPARK_CHARS),
                    color=color,
                    life=random.randint(25, 45),
                    max_life=45,
                ))

        elif explosion_type == 'double':
            # Inner explosion
            for _ in range(num_particles // 2):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(0.2, 0.7)
                self.particles.append(Particle(
                    x=x, y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed * 0.5,
                    char=random.choice(SPARK_CHARS[:4]),
                    color=random.choice(COLORS),
                    life=random.randint(30, 60),
                    max_life=60,
                ))
            # Outer explosion
            for _ in range(num_particles // 2):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(1.0, 1.8)
                self.particles.append(Particle(
                    x=x, y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed * 0.5,
                    char=random.choice(SPARK_CHARS[4:]),
                    color=color,
                    life=random.randint(20, 40),
                    max_life=40,
                ))

        elif explosion_type == 'spiral':
            for i in range(num_particles):
                angle = (i / num_particles) * 4 * math.pi
                speed = 0.3 + (i / num_particles) * 1.2
                self.particles.append(Particle(
                    x=x, y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed * 0.5,
                    char=random.choice(SPARK_CHARS),
                    color=color if i % 2 == 0 else random.choice(COLORS),
                    life=random.randint(25, 55),
                    max_life=55,
                ))

        elif explosion_type == 'heart':
            for i in range(num_particles):
                t = (i / num_particles) * 2 * math.pi
                # Heart parametric equation
                hx = 16 * (math.sin(t) ** 3)
                hy = 13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)
                speed = 0.08
                self.particles.append(Particle(
                    x=x, y=y,
                    vx=hx * speed * 0.05,
                    vy=-hy * speed * 0.025,
                    char=random.choice(['*', '♥', '❤', '●']),
                    color=1,  # Red
                    life=random.randint(35, 65),
                    max_life=65,
                    gravity=0.02,
                ))

        elif explosion_type == 'ring':
            for i in range(num_particles):
                angle = (i / num_particles) * 2 * math.pi
                speed = 1.0 + random.uniform(-0.1, 0.1)
                self.particles.append(Particle(
                    x=x, y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed * 0.5,
                    char='○',
                    color=color,
                    life=random.randint(20, 40),
                    max_life=40,
                    gravity=0.02,
                    drag=0.99,
                ))

        # Maybe show a message
        if random.random() < 0.15:
            msg = random.choice(MESSAGES)
            msg_x = int(x - len(msg) // 2)
            self.messages.append((msg, msg_x, int(y), random.choice(COLORS), 40))

    def update(self):
        """Update all particles, rockets, and messages."""
        # Update rockets
        for rocket in self.rockets[:]:
            if not rocket.update():
                self.explode(rocket.x, rocket.y, rocket.color)
                self.rockets.remove(rocket)

        # Update particles
        self.particles = [p for p in self.particles if p.update()]

        # Update messages
        self.messages = [(t, x, y, c, l - 1) for t, x, y, c, l in self.messages if l > 0]

        # Auto-launch rockets
        if self.rapid_fire:
            if self.frame_count % 5 == 0:
                self.launch_rocket()
        else:
            if random.random() < 0.08:
                self.launch_rocket()

        self.frame_count += 1

    def draw(self):
        """Draw everything to the screen."""
        self.stdscr.erase()

        # Draw ground line
        try:
            ground = "=" * self.width
            self.stdscr.addstr(self.height - 1, 0, ground[:self.width-1], curses.color_pair(3))
        except curses.error:
            pass

        # Draw rocket trails
        for rocket in self.rockets:
            for i, (tx, ty) in enumerate(rocket.trail):
                if 0 <= int(ty) < self.height - 1 and 0 <= int(tx) < self.width:
                    try:
                        char = TRAIL_CHARS[min(i // 2, len(TRAIL_CHARS) - 1)]
                        attr = curses.A_DIM if i < len(rocket.trail) // 2 else curses.A_NORMAL
                        self.stdscr.addch(int(ty), int(tx), char, curses.color_pair(rocket.color) | attr)
                    except curses.error:
                        pass

            # Draw rocket head
            if 0 <= int(rocket.y) < self.height - 1 and 0 <= int(rocket.x) < self.width:
                try:
                    self.stdscr.addch(int(rocket.y), int(rocket.x), '^',
                                     curses.color_pair(rocket.color) | curses.A_BOLD)
                except curses.error:
                    pass

        # Draw particles
        for p in self.particles:
            px, py = int(p.x), int(p.y)
            if 0 <= py < self.height - 1 and 0 <= px < self.width:
                try:
                    # Fade effect based on life
                    if p.brightness > 0.6:
                        attr = curses.A_BOLD
                    elif p.brightness > 0.3:
                        attr = curses.A_NORMAL
                    else:
                        attr = curses.A_DIM

                    self.stdscr.addch(py, px, p.char, curses.color_pair(p.color) | attr)
                except curses.error:
                    pass

        # Draw messages
        for text, mx, my, mc, ml in self.messages:
            if 0 <= my < self.height - 1:
                try:
                    attr = curses.A_BOLD if ml > 20 else curses.A_NORMAL
                    for i, char in enumerate(text):
                        cx = mx + i
                        if 0 <= cx < self.width:
                            self.stdscr.addch(my, cx, char, curses.color_pair(mc) | attr)
                except curses.error:
                    pass

        # Draw instructions
        try:
            instructions = " [SPACE] Launch  [R] Rapid Fire: {}  [Q] Quit ".format(
                "ON" if self.rapid_fire else "OFF"
            )
            start_x = (self.width - len(instructions)) // 2
            self.stdscr.addstr(0, max(0, start_x), instructions[:self.width-1],
                             curses.A_REVERSE)
        except curses.error:
            pass

        self.stdscr.refresh()

    def run(self):
        """Main loop."""
        try:
            while True:
                key = self.stdscr.getch()

                if key == ord('q') or key == ord('Q'):
                    break
                elif key == ord(' '):
                    # Launch from cursor or random position
                    for _ in range(random.randint(1, 3)):
                        self.launch_rocket()
                elif key == ord('r') or key == ord('R'):
                    self.rapid_fire = not self.rapid_fire
                elif key == curses.KEY_RESIZE:
                    self.height, self.width = self.stdscr.getmaxyx()

                self.update()
                self.draw()
                time.sleep(0.03)

        except KeyboardInterrupt:
            pass


def main():
    """Entry point."""
    print("\n✨ Welcome to the Terminal Fireworks Show! ✨\n")
    print("Controls:")
    print("  SPACE - Launch fireworks")
    print("  R     - Toggle rapid fire mode")
    print("  Q     - Quit the show")
    print("\nStarting in 2 seconds...")
    time.sleep(2)

    curses.wrapper(lambda stdscr: FireworksShow(stdscr).run())

    print("\n🎆 Thanks for watching! 🎆\n")


if __name__ == "__main__":
    main()
