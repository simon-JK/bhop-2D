import math

import pygame
import ctypes

ctypes.windll.user32.SetProcessDPIAware()

class Accelerator:
    def __init__(self):
        self.ground_accelerate:float = 5.5
        self.max_velocity_ground:float = 250.0
        self.friction = 5.2

        self.air_accelerate:float = 12.0
        self.max_velocity_air:float = 320.0
        self.air_speed_cap = 30.0

        self.fixed_delta_time:float = 1./64.0

        self.gravity = 800.0
        self.jump_impulse = 302.0

    def accelerate(
            self,
            accel_dir: pygame.Vector2,
            prev_velocity: pygame.Vector2,
            accelerate: float,
            wish_speed: float,
            wish_speed_cap: float
    ) -> pygame.Vector2:

        current_speed = prev_velocity.dot(accel_dir)
        add_speed = wish_speed_cap - current_speed

        if add_speed <= 0:
            return prev_velocity

        accel_speed = accelerate * self.fixed_delta_time * wish_speed
        accel_speed = min(accel_speed, add_speed)

        return prev_velocity + accel_dir * accel_speed

    # code from: https://steamcommunity.com/sharedfiles/filedetails/?id=2982238486
    def move_ground(self, accel_dir:pygame.Vector2, prev_velocity:pygame.Vector2):
        speed:float = prev_velocity.magnitude()
        if speed != 0.0:
            drop:float = speed * self.friction * self.fixed_delta_time
            prev_velocity *= max(speed - drop, 0.0) / speed

        return self.accelerate(accel_dir, prev_velocity, self.ground_accelerate, self.max_velocity_ground, self.max_velocity_ground)

    # code from: https://steamcommunity.com/sharedfiles/filedetails/?id=2982238486
    def move_air(self, accel_dir:pygame.Vector2, prev_velocity:pygame.Vector2):
        return self.accelerate(accel_dir, prev_velocity, self.air_accelerate, self.max_velocity_air, self.air_speed_cap)

    def get_jump_impulse(self) -> float:
        return self.jump_impulse

    def apply_half_gravity(self, vel_z:float):
        return vel_z - 0.5 * self.gravity * self.fixed_delta_time

    def get_optimal_strafe_direction(self, prev_velocity:pygame.Vector2):
        speed = prev_velocity.magnitude()

        if speed == 0.0:
            return None, None

        accel_amount = (
                self.air_accelerate
                * self.fixed_delta_time
                * self.max_velocity_air
        )

        optimal_dot = max(0.0, self.air_speed_cap - accel_amount)

        if speed <= optimal_dot:
            angle = 0.0
        else:
            angle = math.acos(optimal_dot / speed)

        velocity_dir = prev_velocity.normalize()

        right = velocity_dir.rotate_rad(-angle)

        return right

    def get_perfect_strafe_path(self):
        vel = pygame.Vector2(self.max_velocity_ground, 0.0)
        pos = pygame.Vector2(0.0, 0.0)

        path = [pos.copy()]

        vel_z = self.get_jump_impulse()
        pos_z = 0.0

        while pos_z >= 0.0:
            accel_dir = self.get_optimal_strafe_direction(vel)

            vel = self.move_air(accel_dir, vel)
            print(vel.magnitude())

            pos += vel

            vel_z = self.apply_half_gravity(vel_z)
            pos_z += vel_z
            vel_z = self.apply_half_gravity(vel_z)

            path.append(pos.copy())

        return path


def draw_axis(screen, font, screen_mid, max_velocity,tick_spacing=50, tick_length=10):
    axis_color = (0, 0, 0)
    max_color = (255, 255, 0)
    best_color = (255, 0, 0)

    # Tick-Markierungen
    for y in range(int(screen_mid.y) - 350, int(screen_mid.y)+1, tick_spacing):
        pygame.draw.line(
            screen,
            axis_color,
            (screen_mid.x  - tick_length // 2, y),
            (screen_mid.x + tick_length // 2, y),
            2
        )

        # Beschriftung
        label = font.render(str(abs(y - screen_mid.y)), True, axis_color)
        screen.blit(label,  (screen_mid.x - label.get_width() -10, y - label.get_height()//2))

    # draw tick for max_air_velocity 320.0
    pygame.draw.line(
        screen,
        max_color,
        (screen_mid.x - tick_length // 2, screen_mid.y - 320),
        (screen_mid.x + tick_length // 2, screen_mid.y - 320),
        2
    )
    # Beschriftung
    label = font.render(str(abs(320.0)), True, max_color)
    screen.blit(label, (screen_mid.x - label.get_width() - 10, screen_mid.y - 320 - label.get_height() // 2))

    # draw dynamic max reached velocity since the last jump
    pygame.draw.line(
        screen,
        best_color,
        (screen_mid.x - tick_length // 2, screen_mid.y - max_velocity),
        (screen_mid.x + tick_length // 2, screen_mid.y - max_velocity),
        2
    )
    # Beschriftung
    label = font.render(str(abs(round(max_velocity, 1))), True, best_color)
    screen.blit(label, (screen_mid.x + 10, screen_mid.y - max_velocity - label.get_height() // 2))


def draw_yaw(screen, forward:pygame.Vector2):
    center = pygame.Vector2(100.0, 100.0)
    forward_scaled = 50 * forward + center
    pygame.draw.line(screen, (0, 0, 0), center, forward_scaled, width=2)
    pygame.draw.circle(screen, (0, 0, 0), center, 60, width = 2)

def draw_velocity(screen, screen_mid, vel_xy:pygame.Vector2):
    speed = vel_xy.magnitude()
    end_pos = pygame.Vector2(screen_mid.x, screen_mid.y - speed)
    pygame.draw.line(screen, (0, 255, 0), screen_mid, end_pos, 4)


def draw_strafe_path(screen, screen_mid, translation, color):
    if len(translation) >= 2:
        scaled_translation = []
        first_velocity_dir = translation[1]
        degrees = math.degrees(math.atan2(first_velocity_dir.y, first_velocity_dir.x))
        for point in translation:
            scaled_translation.append(0.05 * point.rotate(270 - degrees) + screen_mid)
        pygame.draw.lines(screen, color, False, scaled_translation, 2)


def start_pygame():
    pygame.init()

    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)
    pygame.mouse.get_rel()  # initialen Maus-Delta verwerfen

    font = pygame.font.SysFont(None, 20)
    screen.fill((30, 30, 30))
    clock = pygame.time.Clock()

    print(pygame.display.get_window_size())
    screen_mid = pygame.Vector2(pygame.display.get_window_size())/2
    translation:list = [pygame.Vector2(0., 0.)]
    accelerator = Accelerator()
    on_ground = True
    jump_key_released = True
    vel_xy = pygame.Vector2(0., 0.)
    vel_z = 0.0
    pos_z = 0.0
    yaw:float = 270
    max_velocity = 0.0

    perfect_strafe_right = accelerator.get_perfect_strafe_path()
    perfect_strafe_left = [pygame.Vector2(-1.0 * point.x, point.y) for point in perfect_strafe_right]

    running = True
    while running:
        dt = clock.tick(64)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_SPACE:
                    jump_key_released = True


        mouse_dx, mouse_dy = pygame.mouse.get_rel()
        K = 0.022  # could be the calculation factor
        mouse_sensitivity = 1.30  # my ingame cs sens
        yaw += mouse_dx * mouse_sensitivity * K
        yaw_rad = math.radians(yaw)

        forward = pygame.Vector2(
            math.cos(yaw_rad),
            math.sin(yaw_rad)
        )

        right = pygame.Vector2(
            -math.sin(yaw_rad),
            math.cos(yaw_rad)
        )

        forwardmove = 0.0
        sidemove = 0.0

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            forwardmove += 1.0
        if keys[pygame.K_s]:
            forwardmove -= 1.0
        if keys[pygame.K_d]:
            sidemove += 1.0
        if keys[pygame.K_a]:
            sidemove -= 1.0
        if keys[pygame.K_SPACE] and on_ground and jump_key_released:
            translation: list = [pygame.Vector2(0., 0.)]
            vel_z = accelerator.get_jump_impulse()
            on_ground = False
            jump_key_released = False
            max_velocity = 0.0

        accel_dir = forward * forwardmove + right * sidemove

        if accel_dir.magnitude() != 0.0:
            accel_dir.normalize_ip()

        if on_ground:
            vel_xy = accelerator.move_ground(accel_dir, vel_xy)
        else:
            vel_xy = accelerator.move_air(accel_dir, vel_xy)
            vel_z = accelerator.apply_half_gravity(vel_z)
            translation.append(translation[-1] + vel_xy)

        max_velocity = max(max_velocity, vel_xy.magnitude())
        pos_z = max(0.0, pos_z + vel_z)
        # print(vel_xy)

        if not on_ground:
            vel_z = accelerator.apply_half_gravity(vel_z)
            if pos_z == 0.0:
                on_ground = True


        screen.fill((30, 30, 30))

        draw_strafe_path(screen, screen_mid, perfect_strafe_left, (255, 255, 0))
        draw_strafe_path(screen, screen_mid, perfect_strafe_right, (255, 255, 0))
        draw_strafe_path(screen, screen_mid, translation, (200, 0, 255))
        draw_velocity(screen, screen_mid, vel_xy)
        draw_yaw(screen, forward)
        draw_axis(screen, font, screen_mid, max_velocity)

        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    start_pygame()