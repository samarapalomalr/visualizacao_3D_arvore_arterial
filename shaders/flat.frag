#version 330 core

in vec3 FragPos;
in vec3 Normal;

out vec4 FragColor;

uniform vec3 lightPos;

void main()
{
    vec3 norm = normalize(Normal);
    vec3 lightDir = normalize(lightPos - FragPos);

    float diff = max(dot(norm, lightDir), 0.0);

    // ===== Variação pela altura (eixo Y)
    float heightFactor = clamp((FragPos.y + 5.0) / 10.0, 0.0, 1.0);

    // Tons base
    vec3 deepBlue   = vec3(0.02, 0.05, 0.2);
    vec3 mediumBlue = vec3(0.05, 0.2, 0.6);
    vec3 brightBlue = vec3(0.5, 0.8, 1.0);

    // Mistura pela altura
    vec3 heightColor = mix(deepBlue, mediumBlue, heightFactor);

    // Mistura pela iluminação
    vec3 finalColor = mix(heightColor, brightBlue, diff);

    // Ambiente leve
    finalColor += 0.1 * deepBlue;

    FragColor = vec4(finalColor, 1.0);
}





