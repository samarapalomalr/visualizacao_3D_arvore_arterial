#version 330 core
out vec4 FragColor;
in vec3 Normal;

void main()
{
    vec3 n = normalize(Normal);
    FragColor = vec4(abs(n), 1.0);
}






