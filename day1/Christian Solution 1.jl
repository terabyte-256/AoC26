module AuxiliaryFunctions

    """
     @paran base::Int: The base to use for encoding
     @paran array::Array{Int}: The array of integers to encode
     @return::Int: The encoded polynomial
    """
    function encodePolynomial(base, array)
        return sum(x -> base^x , array)
    end


    """
     @paran rep::Int: The encoded polynomial
     @paran base::Int: The base to use for decoding
     @paran array::Array{Int}: The array of integers to decode
     @return::Function: A function that takes an index and returns the frequency of the number at that index
    """
    function getFrequency(rep, base, array)
        return function (index)
            return (rep ÷ (base^array[index])) % base
        end
    end
end

import .AuxiliaryFunctions

function main() 

    filepath = joinpath(@__DIR__, "numbers.txt")
    numbers = parse.(BigInt, eachline(filepath))

    base = length(numbers) + 1
    rep = AuxiliaryFunctions.encodePolynomial(base, numbers)
    look = AuxiliaryFunctions.getFrequency(rep, base, numbers)

    num_1 = 1
    num_2 = 1
    num_3 = 1

    #MOST COMMON (PART 1)
    for i in 1:length(numbers)
        fq = look(i)
        val = numbers[i]
        if val == numbers[num_1] || val == numbers[num_2] || val == numbers[num_3]
            continue
        end
        if fq > look(num_3) 
            num_3 = i
            if fq > look(num_2)
                num_3, num_2 = num_2, i
                if fq > look(num_1)
                    num_2, num_1 = num_1, i
                end
            end
        end
    end

    #println("The most common number is: ", numbers[num_1], " with frequency: ", look(num_1))
    #println("The second most common number is: ", numbers[num_2], " with frequency: ", look(num_2))
    #println("The third most common number is: ", numbers[num_3], " with frequency: ", look(num_3))
    #println("The product of the three most common numbers is: ", numbers[num_1] * numbers[num_2] * numbers[num_3])
    println(numbers[num_1] * numbers[num_2] * numbers[num_3])


    #LEAST COMMON (PART 2)
    for i in 1:length(numbers)
        fq = look(i)
        val = numbers[i]
        if val == numbers[num_1] || val == numbers[num_2] || val == numbers[num_3]
            continue
        end
        if fq < look(num_3) 
            num_3 = i
            if fq < look(num_2)
                num_3, num_2 = num_2, i
                if fq < look(num_1)
                    num_2, num_1 = num_1, i
                end
            end
        end
    end

    #println("The least common number is: ", numbers[num_1], " with frequency: ", look(num_1))
    #println("The second least common number is: ", numbers[num_2], " with frequency: ", look(num_2))
    #println("The third least common number is: ", numbers[num_3], " with frequency: ", look(num_3))
    #println("The product of the three least common numbers is: ", numbers[num_1] * numbers[num_2] * numbers[num_3])
    println(numbers[num_1] * numbers[num_2] * numbers[num_3])
end

main()