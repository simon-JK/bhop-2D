
# bhop-2D

I want to implement the Quake air-strafing algorithm to visualize movement in 2D, practise strafing in CS, and get some insight into which movements lead to better strafing.

**Sources:**
- [Steam Community Guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2982238486)
- [YouTube](https://www.youtube.com/watch?v=v3zT3Z5apaM)
- [Quake source code – sv_user.c](https://github.com/id-Software/Quake/blob/master/WinQuake/sv_user.c#L190)


**UI:**
![img.png](img.png)

- **Green line:** Current velocity magnitude
- **Red number:** Maximum velocity reached since the last jump (space key pressed)
- **Pink line:** The path taken while jumping and turning
- **Yellow lines:** Optimal strafing paths to gain as much speed as possible during a single jump